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
from tools.translate import _
from report import report_sxw

class df_account_partner_asset_invoice(report_sxw.rml_parse):

    
    def __init__(self, cr, uid, name, context=None):
        super(df_account_partner_asset_invoice, self).__init__(cr, uid, name, context=context)
        self.account_ids = []
        self.total_account = []
        self.query_partner = ""
        self.localcontext.update( {
            'time': time,
            'partners': self.partners,
            'sum_debit': self._sum_debit,
            'sum_credit': self._sum_credit,
            'sum_litige': self._sum_litige,
            'get_fiscalyear': self._get_fiscalyear,
            'get_journal': self._get_journal,
            'get_filter': self._get_filter,
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'get_start_period': self.get_start_period,
            'get_end_period': self.get_end_period,
            'get_partners':self._get_partners,
            'get_target_move': self._get_target_move,
        })
        
    def _sum_debit(self, period_id=False, journal_id=False):
        if journal_id and isinstance(journal_id, int):
            journal_id = [journal_id]
        if period_id and isinstance(period_id, int):
            period_id = [period_id]
        if not journal_id:
            journal_id = self.journal_ids
        if not period_id:
            period_id = self.period_ids
        if not (period_id and journal_id):
            return 0.0
        self.cr.execute('SELECT SUM(debit) FROM account_move_line l '
                        'WHERE period_id IN %s AND journal_id IN %s ' + self.query_get_clause + ' ',
                        (tuple(period_id), tuple(journal_id)))
        return self.cr.fetchone()[0] or 0.0

    def _sum_credit(self, period_id=False, journal_id=False):
        if journal_id and isinstance(journal_id, int):
            journal_id = [journal_id]
        if period_id and isinstance(period_id, int):
            period_id = [period_id]
        if not journal_id:
            journal_id = self.journal_ids
        if not period_id:
            period_id = self.period_ids
        if not (period_id and journal_id):
            return 0.0
        self.cr.execute('SELECT SUM(credit) FROM account_move_line l '
                        'WHERE period_id IN %s AND journal_id IN %s '+ self.query_get_clause+'',
                        (tuple(period_id), tuple(journal_id)))
        return self.cr.fetchone()[0] or 0.0

    def _get_start_date(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''

    def _get_target_move(self, data):
        if data.get('form', False) and data['form'].get('target_move', False):
            if data['form']['target_move'] == 'all':
                return _('All Entries')
            return _('All Posted Entries')
        return ''

    def _get_end_date(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def get_start_period(self, data):
        if data.get('form', False) and data['form'].get('period_from', False):
            return pooler.get_pool(self.cr.dbname).get('account.period').browse(self.cr,self.uid,data['form']['period_from']).name
        return ''

    def get_end_period(self, data):
        if data.get('form', False) and data['form'].get('period_to', False):
            return pooler.get_pool(self.cr.dbname).get('account.period').browse(self.cr, self.uid, data['form']['period_to']).name
        return ''

    def _get_sortby(self, data):
        raise (_('Error'), _('Not implemented'))

    def _get_filter(self, data):
        if data.get('form', False) and data['form'].get('filter', False):
            if data['form']['filter'] == 'filter_date':
                return 'Date'
            elif data['form']['filter'] == 'filter_period':
                return 'Periods'
        return 'No Filter'

    def _sum_debit_period(self, period_id, journal_id=None):
        journals = journal_id or self.journal_ids
        if not journals:
            return 0.0
        self.cr.execute('SELECT SUM(debit) FROM account_move_line l '
                        'WHERE period_id=%s AND journal_id IN %s '+ self.query_get_clause +'',
                        (period_id, tuple(journals)))

        return self.cr.fetchone()[0] or 0.0

    def _sum_credit_period(self, period_id, journal_id=None):
        journals = journal_id or self.journal_ids
        if not journals:
            return 0.0
        self.cr.execute('SELECT SUM(credit) FROM account_move_line l '
                        'WHERE period_id=%s AND journal_id IN %s ' + self.query_get_clause +' ',
                        (period_id, tuple(journals)))
        return self.cr.fetchone()[0] or 0.0

    def _get_fiscalyear(self, data):
        if data.get('form', False) and data['form'].get('fiscalyear_id', False):
            return pooler.get_pool(self.cr.dbname).get('account.fiscalyear').browse(self.cr, self.uid, data['form']['fiscalyear_id']).name
        return ''

    def _get_company(self, data):
        if data.get('form', False) and data['form'].get('chart_account_id', False):
            return pooler.get_pool(self.cr.dbname).get('account.account').browse(self.cr, self.uid, data['form']['chart_account_id']).company_id.name
        return ''

    def _get_journal(self, data):
        codes = []
        if data.get('form', False) and data['form'].get('journal_ids', False):
            self.cr.execute('select code from account_journal where id IN %s',(tuple(data['form']['journal_ids']),))
            codes = [x for x, in self.cr.fetchall()]
        return codes

    def _get_currency(self, data):
        if data.get('form', False) and data['form'].get('chart_account_id', False):
            return pooler.get_pool(self.cr.dbname).get('account.account').browse(self.cr, self.uid, data['form']['chart_account_id']).company_id.currency_id.symbol
        return ''

    def set_context(self, objects, data, ids, report_type=None):
        self.display_partner = data['form'].get('display_partner', 'non-zero_balance')
        obj_move = self.pool.get('account.move.line')
        ctx = data['form'].get('used_context', {})
        ctx.update({'fiscalyear': False, 'all_fiscalyear': True})        
        self.query = obj_move._query_get(self.cr, self.uid, obj='l', context=data['form'].get('used_context', {}))
        self.result_selection = data['form'].get('result_selection')
        
        self.target_move = data['form'].get('target_move', 'all')
        self.direction_selection = data['form'].get('direction_selection', 'past')
        
        partner_selection = data['form'].get('partner_selection')
        if (partner_selection == 'customer'):
            self.res_partner_id = [data['form'].get('customer_id')[0]]
            self.query_partner = "and p.id = %s"
        if (partner_selection == 'supplier'):
            self.res_partner_id = [data['form'].get('supplier_id')[0]]
            self.query_partner = "and p.id = %s"
        elif (partner_selection == 'all_customer'):
            self.cr.execute("select r.id from res_partner r where customer = True")
            self.res_partner_id = self.cr.fetchall()
            if self.res_partner_id:
                self.query_partner = "and p.id in %s"
        elif (partner_selection == 'all_supplier'):
            self.cr.execute("select r.id from res_partner r where supplier = True")
            self.res_partner_id = self.cr.fetchall()
            if self.res_partner_id:
                self.query_partner = "and p.id in %s"
        elif (partner_selection == 'customer_supplier'):
            self.cr.execute("select r.id from res_partner r")
            self.res_partner_id = self.cr.fetchall()
            if self.res_partner_id:
                self.query_partner = ""
   
        self.date_from = data['form'].get('date_from', time.strftime('%Y-%m-%d'))
        
        if (self.result_selection == 'customer' ):
            self.ACCOUNT_TYPE = ('receivable',)
        elif (self.result_selection == 'supplier'):
            self.ACCOUNT_TYPE = ('payable',)
        else:
            self.ACCOUNT_TYPE = ('payable', 'receivable')

        self.cr.execute("SELECT a.id " \
                "FROM account_account a " \
                "LEFT JOIN account_account_type t " \
                    "ON (a.type = t.code) " \
                    "WHERE a.type IN %s " \
                    "AND a.active", (self.ACCOUNT_TYPE,))
        self.account_ids = [a for (a,) in self.cr.fetchall()]
        return super(df_account_partner_asset_invoice, self).set_context(objects, data, ids, report_type=report_type)

    
    def partners(self, form):
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']

        full_result = []
        
        type = " "
        partner_selection = form['partner_selection']
        if (partner_selection == 'customer') or (partner_selection == 'all_customer'):
            type = " and i.type = 'out_invoice' "
            if form.get('out_asset_invoice', False):
                type = " and i.type = 'out_asset_invoice' "
        if (partner_selection == 'supplier') or (partner_selection == 'all_supplier'):
            type = " and i.type = 'in_invoice' "
            
        res_partner = self.pool.get('res.partner')
        args_list = (tuple(self.res_partner_id),)
        self.cr.execute("select i.id, p.ref, p.name, i.date_invoice, i.number, i.partner_id as partner_id, i.residual, i.amount_total from account_invoice i "\
                        "left join res_partner p on (i.partner_id = p.id) where i.state = 'open' "+ type +" " + self.query_partner + " order by p.name", args_list)
        full_account = self.cr.dictfetchall()

        for i in range(7):
            self.total_account.append(0)
            
        #
        # Build a string like (1,2,3) for easy use in SQL query
        partner_ids = []
        for x in full_account:
            if x['partner_id'] not in partner_ids:
                partner_ids.append(x['partner_id'])
        if not partner_ids:
            return []
        
        
        for rec in full_account:
            if not rec.get('name', False):
                rec.update({'name': _('Unknown Partner')})
        #quitar o cambiar
        invoice_ids = [(r['id'], r['amount_total']) for r in full_account]
                
        ## We will now compute Total
        subtotal_row = self._add_invoice_lines(full_account, invoice_ids, partner_ids, form)
        return subtotal_row
    
    
    def _add_invoice_lines(self, cleanarray, invoice_ids, partner_ids, form):
        completearray = []
        future_past = {}
        amount_total = 0.0
        residual = 0.0
        tot_4 = 0.0
        tot_3 = 0.0
        tot_2 = 0.0
        tot_1 = 0.0
        tot_0 = 0.0
        
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']
        
        totals = {}
        for x in invoice_ids:
            totals[x[0]] = x[1]
            
        future_past = {}
        if self.direction_selection == 'future':
            for x in invoice_ids:
                future_past[x[0]] = x[1]
        elif self.direction_selection == 'past':
            for x in invoice_ids:
                future_past[x[0]] = x[1]
                
        history = []
        for x in range(5):
#            args_list = (tuple(partner_ids), tuple(move_state), tuple(self.ACCOUNT_TYPE), self.date_from,)
            args_list = ()
            if self.query_partner:
                args_list =(tuple(partner_ids),)
            dates_query = " (i.date_invoice "
#            dates_query = '(COALESCE(l.date_maturity,l.date)'
            if form[str(x)]['start'] and form[str(x)]['stop']:
                dates_query += ' BETWEEN %s AND %s) and'
                args_list += (form[str(x)]['start'], form[str(x)]['stop'])
            elif form[str(x)]['start']:
                dates_query += ' > %s) and'
                args_list += (form[str(x)]['start'],)
            else:
                dates_query += ' < %s) and'
                args_list += (form[str(x)]['stop'],)
            args_list += (self.date_from,)
            self.cr.execute("select i.id, i.amount_total from account_invoice i "\
                        "left join res_partner p on (i.partner_id = p.id) where i.state = 'open' " + self.query_partner +" and "+ dates_query + " "\
                        "(i.date_invoice <= %s) order by p.name", args_list)
            
            invoice_ids = self.cr.fetchall()

            d = {}
            for x in invoice_ids:
                d[x[0]] = x[1]
            history.append(d)
        
        x = 0
        for invoice in cleanarray:
            values = {}
            ## If choise selection is in the future
            if self.direction_selection == 'future':
                # Query here is replaced by one query which gets the all the partners their 'before' value
                before = False
                if future_past.has_key(invoice['id']):
                    before = [ future_past[invoice['id']] ]
                self.total_account[6] = self.total_account[6] + (before and before[0] or 0.0)
                values['direction'] = before and before[0] or 0.0
            elif self.direction_selection == 'past': # Changed this so people could in the future create new direction_selections
                # Query here is replaced by one query which gets the all the partners their 'after' value
                after = False
                if future_past.has_key(invoice['id']): # Making sure this partner actually was found by the query
                    after = [ future_past[invoice['id']] ]

                self.total_account[6] = self.total_account[6] + (after and after[0] or 0.0)
                values['direction'] = after and after[0] or 0.0

            for i in range(5):
                during = False
                if history[i].has_key(invoice['id']):
                    during = [ history[i][invoice['id']] ]
                # Ajout du compteur
                self.total_account[(i)] = self.total_account[(i)] + (during and during[0] or 0)
                values[str(i)] = during and during[0] or 0.0
            total = False
            if totals.has_key( invoice['id'] ):
                total = [ totals[invoice['id']] ]
            values['total'] = total and total[0] or 0.0
            ## Add for total
            self.total_account[(i+1)] = self.total_account[(i+1)] + (total and total[0] or 0.0)
#            values['name'] = invoice['name']

            
            # For the first element we always add the line
            # type = 1 is the line is the first of the account
            # type = 2 is an other line of the account
            if x==0:
                # We add the first as the header
                #
                ##
                new_header = {}
                new_header['ref'] = ''
                new_header['name'] = invoice['name']
                new_header['type'] = 3
                
                #calculate the totals
                new_header['amount_total'] = invoice['amount_total']
                new_header['residual'] = invoice['residual']
                new_header['4'] = values['4']
                new_header['3'] = values['3']
                new_header['2'] = values['2']
                new_header['1'] = values['1']
                new_header['0'] = values['0']
                
                amount_total = invoice['amount_total']
                residual = invoice['residual']
                tot_4 = values['4']
                tot_3 = values['3']
                tot_2 = values['2']
                tot_1 = values['1']
                tot_0 = values['0']
                
                ##----------------------------------
                completearray.append(new_header)
                #
                invoice['type'] = 1
                invoice.update(values)
                completearray.append(invoice)

            else:
                if cleanarray[x]['partner_id'] <> cleanarray[x-1]['partner_id']:

                    new_header['type'] = 3
                    
                    # we reset the counter
                    amount_total = invoice['amount_total']
                    residual = invoice['residual']
                    tot_4 = values['4']
                    tot_3 = values['3']
                    tot_2 = values['2']
                    tot_1 = values['1']
                    tot_0 = values['0']
                
#                    tot_amount = invoice['amount_total']
                    
                                
                        
                    new_header = {}
                    new_header['ref'] = ''
                    new_header['name'] = invoice['name']
                    new_header['type'] = 3
                    new_header['amount_total'] = amount_total
                    new_header['residual'] = residual
                    new_header['4'] = tot_4
                    new_header['3'] = tot_3
                    new_header['2'] = tot_2
                    new_header['1'] = tot_1
                    new_header['0'] = tot_0
                
                    
                    # we reset the counter
#                    tot_amount = invoice['amount_total']
                    
                    completearray.append(new_header)
                    ##
                    #
                    invoice['type'] = 1
                    invoice.update(values)
                    completearray.append(invoice)

                if cleanarray[x]['partner_id'] == cleanarray[x-1]['partner_id']:
                    
                    # we reset the counter
#                    new_header['total'] = tot_amount                    
                    new_header['type'] = 3
                    
                    amount_total = amount_total + invoice['amount_total']                    
                    residual = residual + invoice['residual']
                    tot_4 = tot_4 + values['4']
                    tot_3 = tot_3 + values['3']
                    tot_2 = tot_2 + values['2']
                    tot_1 = tot_1 + values['1']
                    tot_0 = tot_0 + values['0']
                                     
                    new_header['amount_total'] = amount_total
                    new_header['residual'] = residual
                    new_header['4'] = tot_4
                    new_header['3'] = tot_3
                    new_header['2'] = tot_2
                    new_header['1'] = tot_1
                    new_header['0'] = tot_0
                    
                    #
                    #
                    invoice['type'] = 2
                    
                    invoice.update(values)
                    completearray.append(invoice)

            x = x + 1

        return completearray

    def _sum_debit(self):
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']

        if not self.ids:
            return 0.0
        self.cr.execute(
                "SELECT sum(debit) " \
                "FROM account_move_line AS l " \
                "JOIN account_move am ON (am.id = l.move_id)" \
                "WHERE l.account_id IN %s"  \
                    "AND am.state IN %s" \
                    "AND " + self.query + "",
                    (tuple(self.account_ids), tuple(move_state)))
        temp_res = float(self.cr.fetchone()[0] or 0.0)
        return temp_res

    def _sum_credit(self):
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']

        if not self.ids:
            return 0.0
        self.cr.execute(
                "SELECT sum(credit) " \
                "FROM account_move_line AS l " \
                "JOIN account_move am ON (am.id = l.move_id)" \
                "WHERE l.account_id IN %s" \
                    "AND am.state IN %s" \
                    "AND " + self.query + "",
                    (tuple(self.account_ids), tuple(move_state)))
        temp_res = float(self.cr.fetchone()[0] or 0.0)
        return temp_res

    def _sum_litige(self):
        #gives the total of move lines with blocked boolean set to TRUE for the report selection
        move_state = ['draft','posted']
        if self.target_move == 'posted':
            move_state = ['posted']

        if not self.ids:
            return 0.0
        self.cr.execute(
                "SELECT sum(debit-credit) " \
                "FROM account_move_line AS l " \
                "JOIN account_move am ON (am.id = l.move_id)" \
                "WHERE l.account_id IN %s" \
                    "AND am.state IN %s" \
                    "AND " + self.query + " " \
                    "AND l.blocked=TRUE ",
                    (tuple(self.account_ids), tuple(move_state), ))
        temp_res = float(self.cr.fetchone()[0] or 0.0)
        return temp_res
    
    def _get_direction(self,pos):
        period = self.total_account[int(pos)]
        return period or 0.0
    
    def _get_for_period(self,pos):
        period = self.total_account[int(pos)]
        return period or 0.0

    def _get_partners(self):
        if self.result_selection == 'customer':
            return _('Receivable Accounts')
        elif self.result_selection == 'supplier':
            return _('Payable Accounts')
        elif self.result_selection == 'customer_supplier':
            return _('Receivable and Payable Accounts')
        return ''

report_sxw.report_sxw('report.df_asset_invoice.df_account_partner_asset_invoice', 'res.partner',
          'addons/df_asset_invoice/report/df_account_partner_asset_invoice.rml',parser=df_account_partner_asset_invoice, header="internal")


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: