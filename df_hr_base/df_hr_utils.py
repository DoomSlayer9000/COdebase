# -*- coding: utf-8 -*-
import datetime
from dateutil.relativedelta import relativedelta

def date_range_month(start_month, end_month, year):
    """ Return the start date and the end date. For instance:
    start_month=2, end_month=4, year=2014
    Return (datetime.date(2014, 2, 1), datetime.date(2014, 4, 30))
    @param start_month: integer indicating start month
    @param start_month: integer indicating start month
    @param year: integer indicating the year
    @return: a tuple containing start_date, end_date
    """
    start = start_date = datetime.datetime.strptime(str(year) + "-" + str(start_month) + "-1", "%Y-%m-%d")
    if end_month:
        start = datetime.datetime.strptime(str(year) + "-" + str(end_month) + "-1", "%Y-%m-%d")
    end_date = (start + relativedelta(months=1)) - relativedelta(days=1)
    return start_date.date(), end_date.date()


def _check_unique(self, cr, uid, ids, fields=('name',), context=None):
    """ Checks that fields in fields param must be unique validating upper/lower case
    if any of this field is an string object.
    This method can be used for unicity constraints where any of their fields in
    tuple specification is an string object.
    @param fields: tuple containing fields that must be unique in the database
    @return: True if fields tuple is unique, False otherwise
    For instance:
    ** If you have an sql constraint indicating 'unique(name)' but you must validate
    characters of name in upper/lower case, then you should define a constraint like this:
    _constraints = [
        (_check_unique, 'Name must be unique!', ['name'])
    ]
    ** If you have an sql constraint indicating 'unique(name,company_id)' but you must
    validate characters of name in upper/lower case, then you should define
    a constraint like this:
    def _check_name(self, cr, uid, ids, context=None):
        return _check_unique(self, cr, uid, ids, fields=('name','company_id'))
    _constraints = [
        (_check_name, 'Name must be unique per company!', ['name'])
    ]
    """
    if not isinstance(ids, list):
        ids = [ids]
    fields_get = self.read(cr, uid, ids, list(fields), context=context)[0]
    del fields_get['id']

    def str_values2lower(values_list):
        """ Converts to lower case values in values_list param if value is a str object
        @param values_list: list of values to process
        @return: a list containing str values converted to lower
        """
        return [x.lower() if isinstance(x, (str, unicode)) else x for x in values_list]

    fields_values = str_values2lower(fields_get.values())
    check_ids = self.search(cr, uid, [('id','not in',ids)])
    for read in self.read(cr, uid, check_ids, list(fields), context=context):
        del read['id']
        read_values = str_values2lower(read.values())
        if tuple(read_values)==tuple(fields_values):
            return False
    return True
