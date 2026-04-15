#Python 3.8
import re
import numpy as np
import pandas as pd
#
from .directories import Directories
from .fxrates import FXRates

class Adjusts(Directories):
    """Generic Adjusts"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)        
        self.fxrates_df       = pd.read_pickle(self.fxrate_path)
        self.cols = ['date_royalty',
                     'date_order',
                     'title',
                     'author',
                     'isbn',
                     'marketplace',
                     'royalty_type',
                     'transaction_type',
                     'units_sold',
                     'units_refunded',
                     'net_units_sold',
                     'avg_list_price_without_tax',
                     'avg_offer_price_without_tax',
                     'avg_manufacturing_cost',
                     'royalty',
                     'currency',
                     'asin',
                     'avg_file_size_mb',
                     'avg_delivery_cost']
        self.extra_cols = ['id',
                           'book_type',
                           'usd_royalty',
                          ]

#------------------------------------------------------------------------------

class AdjustsKDP(Adjusts):
    """Adjusting KDP DataFrames"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.raw_kdp_sales_df = pd.read_pickle(self.raw_kdp_msales_path)
                
        
    def _open_and_merge_sheets(self, xlsx_path):
        """Opens a xlsx file containing sales report and merges info on
        ebook sales, paperback sales and harcover sales.

        Args.
        -----
        xlsx_path: str
            file path

        Returns
        -------
        merged: pd.DataFrame
            merged DataFrame    
        """
        ebook = pd.read_excel(xlsx_path, engine='openpyxl', sheet_name='eBook Royalty')
        paper = pd.read_excel(xlsx_path, engine='openpyxl', sheet_name='Paperback Royalty')
        hard  = pd.read_excel(xlsx_path, engine='openpyxl', sheet_name='Hardcover Royalty')
        paper['ISBN']    = paper.loc[:,'ISBN'].astype(str)
        paper['Royalty'] = paper.loc[:,'Royalty'].astype(float)    
        # merging
        merged = paper.merge(ebook, how='outer').merge(hard, how='outer')
        # wrangling date columns
        merged['Royalty Date'] = pd.to_datetime(merged.loc[:,'Royalty Date'])
        merged['Order Date']   = pd.to_datetime(merged.loc[:,'Order Date'])
        merged['Order Date']   = merged['Order Date'].fillna(merged['Royalty Date'])
        return merged
    
    
    def _determine_book_type(self, data, id_value):
        """Determines book type.
        
        Args.
        -----
        data: pd.DataFrame
            DataFrame to be filtered
            
        id_value: str
            string of the id

        Returns
        -------
        btype_dict[type_transaction]: str
            string representing media type
        """
        btype_dict = {        
            'Standard'              :'ebook',
            'Standard - Paperback'  :'paperback', 
            'Kindle Countdown Deals':'ebook',
            # TODO: hardcover and audiobook
        }    
        type_transaction = data.loc[data.id==id_value, 'transaction_type'].values[0]
        return btype_dict[type_transaction]
        
    
    def _wrangle_raw_kdp_df(self, df):
        """
        Adjust some columns
        
        Args.
        -----
        df: pd.DataFrame
            DataFrame to be wrangled
                    
        Returns
        -------
        df: pd.DataFrame
        """        
        df.reset_index(drop=True, inplace=True)
        df.columns = self.cols # inherited from Adjusts
        book_types = pd.CategoricalDtype(categories=['ebook', 'paperback', 'hardcover','audiobook'])
        
        
        df['id'] = df['date_order'].astype(str)+'_'+\
                   df['asin']+'_'+\
                   df['marketplace']+'_'+\
                   df['date_royalty'].astype(str)+'_'+\
                   df['transaction_type']+'_'+\
                   df['royalty_type']
        
        df['book_type'] = df.loc[:,'id'].apply(lambda x:\
                          self._determine_book_type(data=df,id_value=x))\
                          .astype(book_types)                                     
        #
        return df
    
    
    def generate_raw_kdp_sales_df(self, update=True, save=True):
        """Updates ./pkl/raw_kdp_monthly_sales.pkl

        Args.
        -----
        update: bool
            if True, only updates current pkl file
            
        save: bool
            saves pkl in directory

        Returns
        -------
        concat_f: pd.DataFrame
            concatenated monthly sales reports (DataFrames)        
        """
        if update:
            paths    = self.list_sales_files(last_file=True)
            concat_f = self.raw_kdp_sales_df.copy()
        else:
            paths    = self.list_sales_files(last_file=False)
            concat_f = pd.DataFrame([],dtype=float)

        for path in paths:    
            data         = self._open_and_merge_sheets(xlsx_path=path)
            data.columns = self.cols
            concat_f     = pd.concat([concat_f, data])
        
        concat_ff = self._wrangle_raw_kdp_df(concat_f)
        
        if save:
            concat_ff.to_pickle(self.raw_kdp_msales_path)
        return concat_ff
    
#------------------------------------------------------------------------------   

class AdjustsAUD(Adjusts):
    """Adjusting Audible DataFrames"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        #self.raw_audible_sales_df = pd.read_pickle(self.raw_kdp_msales_path)        
    
    
    def _concat_audiobook_dfs(self, df_to_concat, file_path, date):
        """Concatenates audible daily sales dfs.

        Args.
        -----
        df_to_concat: pd.DataFrame
        
        file_path: str
            ptah of file with data to be concatenated
        
        date: str
            string representing date

        Returns
        -------
        df_to_concat: pd.DataFrame
            concatenated (and updated) daily sales reports (DataFrames)
        """
        ##### begins by reading the file
        df             = pd.read_csv(file_path, skiprows=1) 
        title          = df.loc[0,'Title']
        author         = df.loc[0,'Author']
        (al, al_t)     = (df.loc[0,'AL Units'], "AL - Audible Listener - purchases made by members with membership credits.")
        (alop, alop_t) = (df.loc[0,'ALOP Units'], "ALOP - Audible Listener Over Plan - purchases made by members with cash (not with membership credits)")
        (alc, alc_t)   = (df.loc[0,'ALC Units'], "ALC - A la carte - purchases made by customers not in an Audible Listener membership.")
        columns = self.cols + self.extra_cols
        
        for purchase, transaction in [(al, al_t), (alop, alop_t), (alc, alc_t)]:
                                                                       
            df_base = pd.DataFrame({col : [float('nan')] for col in columns})
            df_base['date_royalty'], df_base['date_order'] = date, date
            df_base['title']           = title
            df_base['author']          = author
            df_base['transaction_type']= transaction
            df_base['units_sold']      = purchase
            df_base['book_type']       = 'audiobook'
            
            df_to_concat = pd.concat([df_to_concat, df_base])

        return df_to_concat


    def generate_raw_audible_sales_df(self, update=False, save=True):
        """Updates ./pkl/raw_audible_daily_sales.pkl

        Args.
        -----
        update: bool
            if True, only updates current pkl file
            
        save: bool
            saves pkl in directory

        Returns
        -------
        concat_f: pd.DataFrame
            concatenated daily sales reports (DataFrames)
        """        
        pattern = 'from-(\d{1,2}\_\d{1,2}\_\d{1,4})-to'
        #
        if update:
            paths    = self.list_sales_files(folder='audible', last_file=True)
            #concat_f = self.raw_audible_sales_df.copy()
        else:
            paths    = self.list_sales_files(folder='audible', last_file=False)
            concat_f = pd.DataFrame([],dtype=float)
        
        for path in paths:            
            date = re.findall(pattern, path)[0].split('_')
            if len(date[1]) == 1:
                date[1] = "0" + date[1]
            date = pd.to_datetime(date[-1] + date[0]+ date[1])
            
            concat_f = self._concat_audiobook_dfs(df_to_concat  = concat_f, 
                                                  file_path     = path, 
                                                  date          = date,
                                                  )
        concat_f = concat_f.loc[concat_f.units_sold > 0]
        concat_f.sort_values('date_order').reset_index(drop=True,inplace=True)
        
        if save:
            concat_f.to_pickle(self.raw_aud_dsales_path)        
        
        return concat_f

#------------------------------------------------------------------------------

class Frame(AdjustsKDP, AdjustsAUD, FXRates):
    """DataFrames"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._raw_kdp_sales_df = pd.read_pickle(self.raw_kdp_msales_path)
        self._raw_aud_sales_df = pd.read_pickle(self.raw_aud_dsales_path)
        self._fxrates_df       = pd.read_pickle(self.fxrate_path)
        self._kdp_sales_df     = self.create_kdp_sales_df()
    
    @property
    def raw_kdp_sales_df(self):
        return self._raw_kdp_sales_df
    
    @raw_kdp_sales_df.setter
    def raw_kdp_sales_df(self, value):
        self._raw_kdp_sales_df = value
        return self._raw_kdp_sales_df
    
    @raw_kdp_sales_df.deleter
    def raw_kdp_sales_df(self):
        del self._raw_kdp_sales_df
                
    @property
    def raw_aud_sales_df(self):
        return self._raw_aud_sales_df
    
    @raw_aud_sales_df.setter
    def raw_aud_sales_df(self, value):
        self._raw_aud_sales_df = value
        return self._raw_aud_sales_df
    
    @raw_aud_sales_df.deleter
    def raw_aud_sales_df(self):
        del self._raw_aud_sales_df
        
    @property
    def fxrates_df(self):
        return self._fxrates_df
    
    @fxrates_df.setter
    def fxrates_df(self, value):
        self._fxrates_df = value
        return self._fxrates_df
    
    @fxrates_df.deleter
    def fxrates_df(self):
        del self._fxrates_df
        
    @property
    def kdp_sales_df(self):
        return self._kdp_sales_df
    
    @kdp_sales_df.setter
    def kdp_sales_df(self, value):
        self._kdp_sales_df = value
        return self._kdp_sales_df
    
    @kdp_sales_df.deleter
    def kdp_sales_df(self):
        del self._kdp_sales_df
    
    
    def covert_royalty_value(self, id_value):
        """With id, converts royalty in other currencies to USD
        
        Args.
        ----- 
        id_value: str
            string of the id

        Returns
        -------
        usd_rty: float
            Value of royalties in USD        
        """
        period = pd.Period(self.raw_kdp_sales_df.loc[self.raw_kdp_sales_df.id == id_value, 'date_order'].values[0],"M")
        curr   = self.raw_kdp_sales_df.loc[self.raw_kdp_sales_df.id == id_value, 'currency'].values[0]
        rty    = self.raw_kdp_sales_df.loc[self.raw_kdp_sales_df.id == id_value, 'royalty'].values[0]
        #
        condition = (self.fxrates_df.date == period) & (self.fxrates_df.currency == curr)
        fxrate    = self.fxrates_df.loc[condition, 'amz_fx_rate'].values[0]

        if fxrate == 0:
            fxrate = self.fxrates_df.loc[condition, 'mkt_fx_rate'].values[0]

        usd_rty = rty * fxrate    
        return usd_rty
    
    
    def create_kdp_sales_df(self):
        """Creates standard kdp sales data.
        
        TODO: more statistics columns
        
        Returns
        -------
        kdp_sales_df: pd.DataFrame
            DataFrame containing ebook & paperback sales.       
        """
        kdp_sales_df = self.raw_kdp_sales_df.copy()
        kdp_sales_df['usd_royalty'] = kdp_sales_df['id']\
                                      .apply(lambda x: self.covert_royalty_value(x))
        #        
        kdp_sales_df.sort_values('date_order',inplace=True)
        return kdp_sales_df

#------------------------------------------------------------------------------ 
    
class Expenses(Frame):
    """Classe que lida com expenses"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)        
        self._ad_expenses = pd.read_pickle(self.ad_expenses_path)
        self._ad_expenses_df  = pd.read_excel(self.ad_expenses_f_path)
    
    @property
    def ad_expenses(self):
        return self._ad_expenses
    
    @ad_expenses.setter
    def ad_expenses(self, value):
        self._ad_expenses = value
        return self._ad_expenses
    
    @ad_expenses.deleter
    def ad_expenses(self):
        del self._ad_expenses
        
        
    def manually_add_new_month_expenses(self, 
                                        period, 
                                        usd_exp =0., 
                                        gbp_exp =0., 
                                        cad_exp =0., 
                                        aud_exp =0.,
                                        save    =True):
        """Temporary way to update the expenses dataframe.
        Updates manually. 
        """ 
        period = pd.Period(period,'M')      
        
        gbp_fxr = self.fxrates_df.loc[(self.fxrates_df.currency=='GBP')&\
                                      (self.fxrates_df.date==period),\
                                      'mkt_fx_rate'].values[0]
        cad_fxr = self.fxrates_df.loc[(self.fxrates_df.currency=='CAD')&\
                                      (self.fxrates_df.date==period),\
                                      'mkt_fx_rate'].values[0] 
        aud_fxr = self.fxrates_df.loc[(self.fxrates_df.currency=='AUD')&\
                                      (self.fxrates_df.date==period),\
                                      'mkt_fx_rate'].values[0]
        gbp_afx = self.fxrates_df.loc[(self.fxrates_df.currency=='GBP')&\
                                      (self.fxrates_df.date==period),\
                                      'amz_fx_rate'].values[0]
        cad_afx = self.fxrates_df.loc[(self.fxrates_df.currency=='CAD')&\
                                      (self.fxrates_df.date==period),\
                                      'amz_fx_rate'].values[0] 
        aud_afx = self.fxrates_df.loc[(self.fxrates_df.currency=='AUD')&\
                                      (self.fxrates_df.date==period),\
                                      'amz_fx_rate'].values[0]
        
        df_c = pd.DataFrame([
                (period, usd_exp, 'USD', 1.00000, 1.00000, usd_exp * 1.00000000000000,),
                (period, gbp_exp, 'GBP', gbp_fxr, gbp_afx, gbp_exp * gbp_fxr * 1.0305,), # 3,05 % exchange rate
                (period, cad_exp, 'CAD', cad_fxr, cad_afx, cad_exp * cad_fxr * 1.0305,), # 3,05 % exchange rate
                (period, aud_exp, 'AUD', aud_fxr, aud_afx, aud_exp * aud_fxr * 1.0305,), # 3,05 % exchange rate
             ], columns = self.ad_expenses.columns)

        self.ad_expenses = pd.concat([self.ad_expenses, df_c])        
        self.ad_expenses.sort_values('period',inplace=True)
        self.ad_expenses.reset_index(drop=True, inplace=True)
                                     
        if save:
            self.ad_expenses.to_pickle(self.ad_expenses_path)  
        
        return self.ad_expenses
        
        
    #def get_fx_estimates(self, save=True):
    #    """Merges ad_expenses data with fxrates_df data.
    #    
    #    Args.
    #    ----- 
    #    save: bool
    #        Saves file
    #         Default = True

    #    Returns
    #    -------
    #    self.ad_expenses: pd.DataFrame
    #        DataFrame containing expenses info 
    #    """
    #    right_fx = self.fxrates_df.copy() # herda de Frame
    #    right_fx.rename(columns={'date': 'period',},inplace=True)
    #    self.ad_expenses = self.ad_expenses.merge(right_fx, on=['period', 'currency'], how='inner')
    #    # add new col
    #    self.ad_expenses['usd_est_expense'] = self.ad_expenses.expense * self.ad_expenses.mkt_fx_rate
    #    
    #    if save:
    #        self.ad_expenses.to_pickle(self.ad_expenses_path)        
    #    
    #    return self.ad_expenses
            
        
#------------------------------------------------------------------------------            
            
            
            