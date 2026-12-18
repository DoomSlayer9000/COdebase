import time
from osv import osv
from report import report_sxw
from datetime import datetime, date, timedelta

class df_hr_analysis_indicators_report(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context=None):
        super(df_hr_analysis_indicators_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
                                  'cr': cr,
                                  'uid': uid,                                  
                                  'get_indicators_value_year': self.get_indicators_value_year,
                                  'get_indicators_value_month': self.get_indicators_value_month,           
        })
        
    def get_indicators_value_year(self, cr, uid):
        """
             Return the year, company_name and the month of the report. 
            
            :param self: the self object of class Python,                       
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.            
            
            :return: dictionary with
                * keys: Keys of year, company_name, month
                * values: Value as appropriate
        
        """
        result = []
        parent_croostab_ids = self.pool.get('df.hr.analysis.indicators.crosstab.year').search(cr,uid,[])
        objects = self.pool.get('df.hr.analysis.indicators.crosstab.year').read(cr, uid, parent_croostab_ids)
        for obj in objects:
            res = {}
            res['year']=obj['year']
            res['company_name']=obj['company_name']
            res['month']= datetime.now().month
            result.append(res)
        return result
        
        
    def get_indicators_value_month(self,cr,uid,year,company_name):        
        """
             Return the number of line, the name, the unit of measure, 
             the formula and the values per month for each of the registers of the report. 
            
            :param self: the self object of class Python,                       
            :param cr: the current row, from the database cursor,
            :param uid: the current users ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later,
            :param year: Year of the report,
            :param company_name: Company name.            
            
            :return: dictionary with
                * keys: Keys.
                * values: Value as appropriate
        
        """
        result = []
        croostab_ids = self.pool.get('df.hr.analysis.indicators.crosstab').search(cr,uid,[('year','=',year),('company_name','=',company_name)])
        objects = self.pool.get('df.hr.analysis.indicators.crosstab').read(cr, uid, croostab_ids)
        for obj in objects:
            res = {}
            res['line']=obj['line']
            res['name']=obj['name']
            res['um']=obj['um']
            res['formula']=obj['formula']
            res['1']=obj['1']
            res['2']=obj['2']
            res['3']=obj['3']
            res['4']=obj['4']
            res['5']=obj['5']
            res['6']=obj['6']
            res['7']=obj['7']
            res['8']=obj['8']
            res['9']=obj['9']
            res['10']=obj['10']
            res['11']=obj['11']
            res['12']=obj['12']
            res['style']= obj['style']             
            result.append(res)
        return result
            
        
report_sxw.report_sxw('report.df_hr_analysis_indicators_report', 'df.hr.analysis.indicators', 'df_hr_prepayroll/report/df_hr_analysis_indicators_report.rml', parser=df_hr_analysis_indicators_report)

