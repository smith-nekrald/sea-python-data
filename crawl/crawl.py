""" Contains methods for getting vessel list,
as well as getting information for every single vessel.
"""

import time
import os
import pathlib
import logging

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from crawl.maersk_data import CrawlData
from crawl.maersk_data import ScheduleEntry
from crawl.maersk_data import export_crawled
from crawl.maersk_data import filter_data
from crawl.maersk_data import import_crawled
from crawl.maersk_data import crawled_data_analysis
from crawl.table import extract_array_from_table
from crawl.table import extract_dict_from_table


# The following names were not found during execution,
# therefore we ban it to make crawling work.
ignored_names = ['Nedlloyd Barentsz',
                 'Maersk Mc-Kinney Moller',
                 'Nedlloyd Drake',
                 'Nedlloyd de Liefde',
                 'Thuro Maersk',
                 'Thies Maersk',
                 'Maersk Londrina',
                 'Sea-land Meteor',
                 'Sea-land Champion',
                 'Sea-land Racer',
                 'Sea-land Eagle',
                 'Maersk Ahram',
                 'Sea-land Mercury']


# The following names are spelled differently
# in the vessel list and in the page with schedules.
mapped_names = {'Soro Maersk': 'Soroe Maersk'}


def set_vessel_list(crawl_data: CrawlData):
    """ Sets vessel list in crawled data from url:
    https://www.maerskline.com/en-ca/social/vessel-overview

    PhantomJS required to be installed.
    """
    logging.info("Started getting vessel list...")
    if not crawl_data.vessel_info_done:
        browser = webdriver.PhantomJS()
        url_vessel_list = 'https://www.maerskline.com/en-ca/social/vessel-overview'
        browser.get(url_vessel_list)
        content = browser.page_source
        browser.quit()

        soup = BeautifulSoup(content, "lxml")
        tables = soup.findAll('table')
        crawl_data.vessel_field_names, crawl_data.array_vessel_data = extract_array_from_table(tables[0])
        crawl_data.vessel_info_done = True
        export_crawled(crawl_data)
        logging.info("Done: obtained vessel list.")
    else:
        logging.info("Done: no need to get vessel list.")


def do_parse_query(crawl_data: CrawlData, ship_data, page_source):
    """ Parses result of single query.
    Writes information to crawl_data.
    """
    logging.info("Entered into parsing query...")
    soup = BeautifulSoup(page_source, "lxml")
    tables = soup.findAll('table')
    imo_vessel_number = ship_data[1]
    if len(tables) > 1:

        # Processing table with schedule.
        port_info_table = tables[0]
        header, ship_history = extract_array_from_table(port_info_table)
        for info_entry in ship_history:
            schedule_entry = ScheduleEntry(info_entry)
            if imo_vessel_number not in crawl_data.schedules_data:
                crawl_data.schedules_data[imo_vessel_number] = []
            target_array = crawl_data.schedules_data[imo_vessel_number]
            if len(target_array) == 0 or target_array[-1] != schedule_entry:
                crawl_data.schedules_data[imo_vessel_number].append(schedule_entry)

        # Processing table with information about vessel.
        vessel_info_table = tables[1]
        extended_vessel_data = extract_dict_from_table(vessel_info_table)
        if len(extended_vessel_data) > 0 or imo_vessel_number not in crawl_data.dict_vessel_data:
            crawl_data.dict_vessel_data[imo_vessel_number] = extended_vessel_data
        logging.info("Done parsing query!")
    else:
        logging.info("Nothing to parse for current query!")


def init_vessel_name(browser, ship_name):
    """ Initializes vessel name in browser on page
            'https://my.maerskline.com/schedules/vessel'
    """

    logging.info("Started init for vessel with name: " + ship_name + ".")
    browser.get('https://my.maerskline.com/schedules/vessel')
    action = webdriver.ActionChains(browser)
    action.move_to_element(
            browser.find_element_by_id('select2-chosen-1'))
    action.perform()
    action.click(
            browser.find_element_by_id('select2-chosen-1'))
    action.perform()
    entry = browser.find_element_by_id('s2id_autogen1_search')
    entry.send_keys(ship_name)
    element = WebDriverWait(browser, 20).until(
            EC.presence_of_element_located(
                (By.ID, "select2-result-label-2")))
    entry.send_keys(Keys.RETURN)
    logging.info("Finished vessel initialization.")


def init_dates(browser, ship_name, start_date, finish_date, except_count=0):
    """ Initializes dates in browser. Calls init_vessel_name with parameters browser, ship_name.
    Uses dirty exception hack to break anti-crawling protection.
    """
    logging.info("Start initializing dates.")
    time.sleep(1)
    try:
        init_vessel_name(browser, ship_name)
        from_date_field = browser.find_element_by_id("b-vesselFromDate")
        from_date_field.clear()
        from_date_field.send_keys(start_date)
        from_date_field.send_keys(Keys.RETURN)
        to_date_field = browser.find_element_by_id("b-vesselToDate")
        to_date_field.clear()
        to_date_field.send_keys(finish_date)
        to_date_field.send_keys(Keys.RETURN)

        action = webdriver.ActionChains(browser)
        action.move_to_element(
            browser.find_element_by_id(
                'schedulesByVesselSearchButton')).click().perform()
        browser.implicitly_wait(5)

    # This dirty hack is used to break protection on Maersk web-site.
    except:
        if except_count > 20:
            raise RuntimeError("Exception for init_dates repeated for 20 times.")
        logging.info("Exception. Try to redo initializing dates.")
        time.sleep(20)
        init_dates(browser, ship_name, start_date, finish_date, except_count + 1)

    logging.info("Finished initializing dates.")


def do_query_mining(crawl_data: CrawlData):
    """ Sequentially crawles data for all vessels in
    crawl_data.array_vessel_data.
    Writes crawled information back to crawl_data.
    After each vessel is processed, performs pickling
    via export_crawled.
    """
    logging.info("Entered Mining Stage...")
    last_vessel_index = crawl_data.last_vessel_index
    array_vessel_data = crawl_data.array_vessel_data

    # Dates used for crawling. Long time diapason is not allowed, so
    # we use short diapasons as neighboring dates in the following list.
    dates = ['01/03/2016', '01/05/2016', '01/07/2016', '01/09/2016',
             '01/11/2016', '01/01/2017', '01/03/2017']
    query_count = 0
    browser = None
    for ship_index in range(last_vessel_index + 1, len(array_vessel_data)):
        logging.info("Processing ship index = " + str(1 + ship_index) + " of " + str(len(array_vessel_data)) + "...")
        if browser is None:
            browser = webdriver.Firefox()

        # Check if we need to update browser session.
        query_count += 1
        update_count = 5
        if query_count == update_count:
            logging.info("Time to pause browser...")
            query_count = 0
            time.sleep(10)
            browser.get('https://my.maerskline.com/schedules/vessel')
            logging.info("Browser started again. ")

        # Actions for setting ship name.
        ship_data = array_vessel_data[ship_index]
        logging.info(f"Ship Data: {ship_data}.")
        ship_name = ship_data[0]

        if ship_name in mapped_names:
            ship_name = mapped_names[ship_name]

        if ship_name in ignored_names:
            logging.info("Ship with name: " + ship_name + " is ignored.")
            continue

        for index in range(0, len(dates) - 1):
            start_date = dates[index]
            finish_date = dates[index + 1]
            init_dates(browser, ship_name, start_date, finish_date)
            content = browser.page_source
            do_parse_query(crawl_data, ship_data, content)
        # Doing data backup.
        crawl_data.last_vessel_index = ship_index
        export_crawled(crawl_data)
        logging.info("Processing for ship index = " + str(ship_index + 1) + " is done.")
    if browser is not None:
        browser.quit()
        filter_data(crawl_data)
        export_folder: str = str(pathlib.Path(__file__).parent.parent)
        path_to_file: str = os.path.join(export_folder, 'pickle.dat')
        export_crawled(crawl_data, path_to_file)


def crawl_main() -> CrawlData:
    """ Performs crawling and data analysis.
    Returns crawled data.
    """

    folder_with_pickle: str = str(pathlib.Path(__file__).parent.parent)
    path_to_pickle: str = os.path.join(folder_with_pickle, 'pickle.dat')

    crawl_data: CrawlData
    if os.path.isfile(path_to_pickle):
        logging.info(f'Loading from {path_to_pickle}.')
        crawl_data: CrawlData = import_crawled(path_to_pickle)
    else:
        logging.info(f'Create new CrawlData.')
        crawl_data = CrawlData()

    logging.info(f"Function crawl_main: vessel_info_done: {crawl_data.vessel_info_done}")
    logging.info(f"Function crawl_main: last_vessel_index: {crawl_data.last_vessel_index}")

    set_vessel_list(crawl_data)
    do_query_mining(crawl_data)
    crawled_data_analysis(crawl_data, False, False)
    return crawl_data
