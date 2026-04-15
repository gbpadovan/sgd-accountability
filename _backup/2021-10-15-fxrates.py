"""
https://pydata.github.io/pandas-datareader/
> pip install pandas-datareader
"""
import pandas as pd
import pandas_datareader.data as web
#
from .root import Root


class FXRates(Root):
    """
    Pulls FX data
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.currencies = {
                            "EUR":"CADUSD=X",
                            "CAD":"CADUSD=X",
                            "AUD":"AUDUSD=X",
                            "GBP":"GBPUSD=X",
                            "JPY":"JPYUSD=X",
                            "INR":"INRUSD=X",
                            "MXN":"MXNUSD=X",
                            "BRL":"BRLUSD=X",
                          }
        self.months =   {
                        'jan-21':{
                            'start':'2021-01-01',
                            'end'  :'2021-01-31',
                        },
                        'feb-21':{
                            'start':'2021-02-01',
                            'end'  :'2021-02-28',
                        },
                        'mar-21':{
                            'start':'2021-03-01',
                            'end'  :'2021-03-31',
                        },
                        'apr-21':{
                            'start':'2021-04-01',
                            'end'  :'2021-04-30',
                        },
                        'may-21':{
                            'start':'2021-05-01',
                            'end'  :'2021-05-31',
                        },
                        'jun-21':{
                            'start':'2021-06-01',
                            'end'  :'2021-06-30',
                        },
                        'jul-21':{
                            'start':'2021-07-01',
                            'end'  :'2021-07-31',
                        },
                        'ago-21':{
                            'start':'2021-08-01',
                            'end'  :'2021-08-31',
                        },
                        'sep-21':{
                            'start':'2021-09-01',
                            'end'  :'2021-09-30',
                        },
                        'oct-21':{
                            'start':'2021-10-01',
                            'end'  :'2021-10-31',
                        },
                        'nov-21':{
                            'start':'2021-11-01',
                            'end'  :'2021-11-30',
                        },
                        'dec-21':{
                            'start':'2021-12-01',
                            'end'  :'2021-12-31',
                        },
                    }
        

    def get_close_monthly_rate(self, cur, month):
        """
        Returns the last price of the month
        """
        currency = self.currencies[cur]
        start    = self.months[month]['start']
        end      = self.months[month]['end']
        close_monthly_rate = web.DataReader(currency, 'yahoo', start, end).tail(1)['Adj Close'].values[0]
        return close_monthly_rate