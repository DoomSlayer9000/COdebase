# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
import time
from datetime import datetime
from dateutil.relativedelta import relativedelta
from osv import osv, fields
from operator import itemgetter
from tools.translate import _

class df_invoice_close_period(osv.osv_memory):
    """    
    This wizard will provide the partner invoice report by periods, between any two dates.
    """
    _name = 'account.invoice.close.period'
    _description = 'Close Invoice Period'
    
    _columns = {
        'period_length':fields.integer('Period Length (days)', required=True),
    }
    _defaults = {
        'period_length': 30,
    }


df_invoice_close_period()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
