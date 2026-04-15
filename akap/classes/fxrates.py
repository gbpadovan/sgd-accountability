"""
https://pydata.github.io/pandas-datareader/
> pip install pandas-datareader
"""
from datetime import datetime
import pandas as pd
import pandas_datareader.data as web
#
from .directories import Directories


class FXRates(Directories):
    """
    Pulls FX data
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.currencies = {
                            "EUR":"EURUSD=X",
                            "CAD":"CADUSD=X",
                            "AUD":"AUDUSD=X",
                            "GBP":"GBPUSD=X",
                            "JPY":"JPYUSD=X",
                            "INR":"INRUSD=X",
                            "MXN":"MXNUSD=X",
                            "BRL":"BRLUSD=X",
                          }
        
        self.months =   pd.DataFrame({
                            'date' : pd.period_range(start='2021-01-01', end='2021-12-12', freq='M'),
                            'start': pd.date_range(end='2021-12-31',periods=12, freq='MS'),
                            'end'  : pd.date_range(end='2021-12-31',periods=12, freq='M'),
                        })

        
    def get_close_monthly_rate(self, cur, month, alternative_end_date=None):
        """
        Returns the last price of the month
        """
        currency = self.currencies[cur]
        start    = self.months.loc[self.months.date == month, 'start'].values[0]
        if alternative_end_date is not None:
            end = alternative_end_date
        else:        
            end  = self.months.loc[self.months.date == month, 'end'].values[0]
        close_monthly_rate = web.DataReader(currency, 'yahoo', start, end).tail(1)['Adj Close'].values[0]
        return month, cur, close_monthly_rate
    
        
    def create_fxrate_df(self, save=True, use_last_date=False):
        """
        Pulls fx info.. Creates a dataframe containing fxrates.
        """
        cols  = ['date','currency','mkt_fx_rate','amz_fx_rate']        
        rates = []
        this_period = pd.Period(datetime.today(),'M')
                
        for period in self.months.date:
            if period < this_period:
                for curr in self.currencies.keys():
                    rates.append(self.get_close_monthly_rate(cur=curr, month=period))
                
                # adds dollar at the looping end
                rates.append((period, 'USD', 1., 1.))
            elif period == this_period and use_last_date:
                for curr in self.currencies.keys():
                    rates.append(self.get_close_monthly_rate(cur=curr, 
                                                             month=period, 
                                                             alternative_end_date=datetime.today()))
                
                # adds dollar at the looping end
                rates.append((period, 'USD', 1., 1.))
            else:
                break
        data = pd.DataFrame(rates, columns=cols)
        data.amz_fx_rate.fillna(0, inplace=True)
        
        if save:
            data.to_pickle(self.fxrate_path)
        
        return data
                
        
    