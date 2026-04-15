import os
import time
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
#
from .root import Root


class Driver(Root):
    """Navegador Selenium."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        _DRIVER_PATH   = os.path.abspath(r".\drivers\chromedriver\chromedriver.exe")        
        _DOWNLOAD_PATH = "C:\\Users\\Acer\\Downloads\\"
        
        chrome_options = webdriver.ChromeOptions()        
        chrome_options.add_argument('window-size=1366x768')       
        # 1:allow, 2:block 
        chrome_options.add_experimental_option("prefs", {\
                "profile.default_content_setting_values.automatic_downloads" : 1,
                "download.default_directory"                                 : _DOWNLOAD_PATH,
                #"profile.default_content_setting_values.notifications"      : 1, 
        })
        self.driver  = webdriver.Chrome(_DRIVER_PATH, options = chrome_options)        

        

    def wait(self, sec=0.5):
        """Tempo que o driver vai ficar 'parado'
        Args:
        -----
        sec: float
            tempo em segundos        
        """
        time.sleep(sec)
        return self
    
    
    def start(self, url):
        """Inicia/vai até site"""
        self.driver.get(url)
        return
    
    
    def end_session(self):
        """Finaliza app"""
        self.driver.close()
        return


    def press(self, element, kind = 'xpath', double_click=False):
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
        if kind == 'xpath':
            location = self.driver.find_element_by_xpath(element)
        elif kind == 'id':
            location = self.driver.find_element_by_id(element)
        else:
            raise Exception("providencie um elemento 'xpath' ou 'id'.")

        action = ActionChains(self.driver)
        action.move_to_element(location)
        if double_click == True:
            action.double_click()
        else:
            action.click()
        action.perform()
        return
    
    
    def fill(self, element, fill_with, kind = 'xpath'):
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

        if kind == 'xpath':
            location = self.driver.find_element_by_xpath(element)
        elif kind == 'id':
            location = self.driver.find_element_by_id(element)
        else:
            raise Exception("providencie um elemento 'xpath' ou 'id'.")

        location.send_keys(fill_with)
        return


    def get_page_source(self):
        """Usa selenium para pegar código fonte da página"""
        self.wait(0.75) 
        self.pg_src = self.driver.page_source
        return


    def get_soup_and_tags(self):
        """Transforma page source em em Soup e retorna
        uma lista de tags de interesse"""
        self.soup = BeautifulSoup(self.pg_src, 'html.parser')   
        return self.soup
    
#==============================================================================================#    
    
class ACXdriver(Driver):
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