# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#
#    Copyright (c) 2011 Noviat nv/sa (www.noviat.be). All rights reserved.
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
from report import report_sxw
aux = 0.00
count = 0

class account_statement_report(report_sxw.rml_parse):

        def __init__(self, cr, uid, name, context=None):
            super(account_statement_report, self).__init__(cr, uid, name, context=context)
            self.localcontext.update( { 'time': time,
                                         'calculate_saldo': self.calculate_saldo, 
                                         'clear_aux': self.clear_aux,
                                         'counter': self.counter,
                                         'initial_counter': self.initial_counter,
                                         'get_counter': self.get_counter                  
                                    })
        
        def initial_counter(self):
            global count 
            count = 0
            
        def counter(self):
            global count 
            count = count + 1  
        
        def get_counter(self):
            global count 
            return count      
        
        def clear_aux(self):
            global aux 
            aux = 0
            
        def calculate_saldo(self, lines, saldo_initial_bank, nature):
            global aux
            if aux == 0:
                if nature =='credit':
                    for o in lines:
                        o.saldo = saldo_initial_bank + o.amount
                        o.saldo = round(o.saldo,2)
                        saldo_initial_bank = o.saldo
                        aux = o.saldo
                else:
                    for o in lines:
                        o.saldo = saldo_initial_bank - o.amount
                        o.saldo = round(o.saldo,2)
                        saldo_initial_bank = o.saldo
                        aux = o.saldo
            else:
                if nature =='credit':
                    for o in lines:
                        o.saldo = aux + o.amount
                        o.saldo = round(o.saldo,2)
                        aux = o.saldo
                else:
                    for o in lines:
                        o.saldo = aux - o.amount
                        o.saldo = round(o.saldo,2)
                        aux = o.saldo 
                        

report_sxw.report_sxw(
    'report.account_statement_report',
    'account.bank.statement',
    'df_finance/df_bank/report/report_account_statement.rml',
    parser=account_statement_report,
    header='internal'
)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
