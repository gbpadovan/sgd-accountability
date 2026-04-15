#Python 3.8
import os
#
from .root import Root


class Directories(Root):
    """
    Class containing relevant directories
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # folders
        self.daily_kdp_sales_path = 'C:\\dados_\\empreender\\kdp_audible\\accountability\\earnings_reports\\kdp\\sales_dashboard'
        self.daily_aud_sales_path = 'C:\\dados_\\empreender\\kdp_audible\\accountability\\earnings_reports\\audible\\daily_raw'
        self.month_aud_sales_path = 'C:\\dados_\\empreender\\kdp_audible\\accountability\\earnings_reports\\audible\\monthly_raw'
        # files
        self.ad_expenses_f_path   = 'C:\\dados_\\empreender\\kdp_audible\\accountability\\ad_expenses\\ad_expenses.xlsx'
        self.raw_kdp_msales_path  = os.path.abspath('.\\pkl\\raw_kdp_monthly_sales.pkl') # renomear para daily
        self.raw_aud_dsales_path  = os.path.abspath('.\\pkl\\raw_audible_daily_sales.pkl')
        self.raw_aud_msales_path  = os.path.abspath('.\\pkl\\raw_audible_monthly_sales.pkl')
        self.fxrate_path          = os.path.abspath('.\\pkl\\2021_fxrates.pkl')
        self.ad_expenses_path     = os.path.abspath(".\\pkl\\2021_monthly_basis_ad_expenses.pkl")
                
        
    def list_sales_files(self, folder='kdp_daily', last_file=False):
        """Creates a list of paths from sales report

        Args.
        -----
        folder: str
            Can be either 'kdp' or 'audible'.
            Defult='kdp', 
        
        last_file: bool
            Only presents the path of the last file.
            Defult=False

        Returns
        -------
        list_of_paths: list
            list containing either a collections of file paths
            or the path of the last file in a folder.
        """
        if folder == 'kdp_daily':        
            folder_ = self.daily_kdp_sales_path
        
        elif folder == 'audible_daily':
            folder_ = self.daily_aud_sales_path
            
        elif folder == 'audible_monthly':
            folder_ = self.month_aud_sales_path
        
        files         = os.listdir(folder_)
        list_of_paths = [os.path.join(folder_, file) for file in files]
        
        if last_file:
            return [list_of_paths[-1]]
        else:
            return list_of_paths