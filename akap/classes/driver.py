import os
import time
from dataclasses import dataclass
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
#
from .root import Root


@dataclass
class Elements:
    """XPATH"""
    sales_n_mkt_button:str = '//*[@id="side-menu-link-5-label"]/span'
    date_box_start:str     = '//*[@id="datePicker-start"]'
    date_box_end:str       = '//*[@id="datePicker-end"]'
    download_b:str         ='//*[@id="app-layout-content-1"]/main/div/div/div/div/div[4]/div[3]/div[2]/div[1]/div/div/div/span/div[1]/button'
    option_csv:str         = '/html/body/div[4]/div/div/div/div/div/div[2]/div/div[2]/label'
    csv_b:str              = '/html/body/div[4]/div/div/div/div/div/div[2]/div/div[2]/label/input'
    
    

#==============================================================================================#


class Driver(Root):
    """Enters the site and do stuff"""    
    def __init__(self, url):
        self.url        = url
        self.el         = Elements()
        self.driver     = self._initialize_driver()
        
        
    def _initialize_driver(self):
        driver = webdriver.Chrome()
        driver.get(self.url)
        return driver
    

    def _locate_element(self, element, wait, kind):
        """
        Acha um elemento 'clicável' e clica.
        Args.
        -----
        element: str
            nome do elemento.

        kind: str
            tipo de elemento.
            Default = 'xpath'
        """
        if kind == 'xpath':
            #location = self.driver.find_element(By.XPATH, element)
            location = WebDriverWait(self.driver, wait).until(
                EC.element_to_be_clickable(
                    (By.XPATH, element)
                ))
        elif kind == 'id':
            #location = self.driver.find_element(By.ID, element)
            location = WebDriverWait(self.driver, wait).until(
                EC.element_to_be_clickable(
                    (By.ID, element)
                ))
        else:
            raise Exception("providencie um elemento 'xpath' ou 'id'.")
        return location
    
    
    def _press(self, element, wait, kind = 'xpath', double_click=False):
        """
        Acha um elemento 'clicável' e clica.
        Args.
        -----
        element: str
            nome do elemento.

        kind: str
            tipo de elemento.
            Default = 'xpath'

        double_click: bool
            Se True, dá um clique duplo.
        """        
        location = self._locate_element(element, wait, kind)

        action = ActionChains(self.driver)
        action.move_to_element(location)
        if double_click == True:
            action.double_click()
        else:
            action.click()
        action.perform()
        return


    def _fill(self, element, wait, fill_with, kind = 'xpath'):
        """
        Preenche um formulário.

        Args.
        -----
        element: str
            nome do elemento.

        fill_with: str
            texto do que vai digitar.

        kind: str
            tipo de elemento.
            Default = 'xpath'
        """
        location = self._locate_element(element, wait, kind)
        location.send_keys(fill_with)
        return
#################################################################################
#################################################################################

    
#==============================================================================================#    
    
class ACXdriver(Browse):
    """Navegador Selenium para coletar informações no ACX."""
    def __init__(self, cookies=None, **kwargs):
        super().__init__(**kwargs)
        self._cookies  = cookies
  
    @property
    def cookies(self):
        return self._cookies

    @cookies.setter
    def cookies(self, new_value):
        self._cookies = new_value
        return self._cookies

    @cookies.deleter
    def cookies(self):
        del self._cookies


    def add_cookies(self):
        """
        Add cookies to driver.
        
        OBS:
        ----
        It's needed to remove the key:value:

        {"sameSite": "unspecified",}

        from all cookies.
        """
        if self.cookies is not None:           
        
            self.driver.get('https://www.acx.com/')
            #self.driver.get('https://www.acx.com/sales/dashboard')
            
            for cookie in self.cookies:
                cookie.pop('sameSite', None) # removing {"sameSite": "unspecified",}
                self.driver.add_cookie(cookie)
        else:
            raise Exception('Cookies not avaiable')
           
        
    def enter_sales_dashboard(self):
        """enters salesdashboard"""
        click_logo = '//*[@id="acxTestMenuNavigation"]/div[2]/a/img'
        self.press(element=click_logo, kind = 'xpath', double_click=False)
        self.wait(0.5)
        #
        click_dashboard = '//*[@id="acxTestMyProjectsLink"]'
        self.press(element=click_dashboard, kind = 'xpath', double_click=False)
        self.wait(0.5)
        #
        click_sales_dashboard = '//*[@id="a-page"]/div[2]/div[2]/div[1]/div[2]/a'
        self.press(element=click_sales_dashboard, kind = 'xpath', double_click=False)
        self.wait(4.)
        return


    def download_csv_by_dates(self, dates):
        """download_csv_by_dates
        
        Args:
        -----
        dates: list[str]
            List of string representing dates in the format
            %m/%d/%Y
        
        Returns:
        -------        
        """
        date_ini_xpath = '//*[@id="startDate"]'
        date_end_xpath = '//*[@id="endDate"]'
        button_rfr     = '//*[@id="refreshButton"]/button/span'
        downld_csv     = '//*[@id="salesExport"]/div/span[5]/a'    

        for date in dates:
            self.driver.find_element_by_xpath(date_ini_xpath).send_keys(Keys.BACKSPACE*20)
            self.wait(1.5)
            self.driver.find_element_by_xpath(date_ini_xpath).send_keys(date)
            self.wait(0.5)
            self.driver.find_element_by_xpath(date_end_xpath).send_keys(Keys.BACKSPACE*20)
            self.wait(1.5)
            self.driver.find_element_by_xpath(date_end_xpath).send_keys(date)
            self.wait(0.5)
            self.press(element=button_rfr, kind = 'xpath', double_click=False)
            self.wait(0.5)
            self.press(element=downld_csv, kind = 'xpath', double_click=False)

        return
    
    
#==============================================================================================#    