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
from osv import fields, osv
from report import report_sxw
import time
from datetime import datetime
from tools.translate import _
from dateutil.relativedelta import relativedelta


class df_cash_flow(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context=None):
        super(df_cash_flow, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_income_indicator': self._get_income_indicator,
            'get_outcome_indicator': self._get_outcome_indicator,
            'get_period1': self._get_period1,
            'get_period2': self._get_period2,
            'get_period3': self._get_period3,
            'get_period4': self._get_period4,
            'get_period5': self._get_period5,
            'get_period6': self._get_period6,
            'get_balances1': self._get_balances1,
            'get_total1': self._get_total1,
            'get_total2': self._get_total2,
            'get_total3': self._get_total3,
            'get_total4': self._get_total4,
            'get_total5': self._get_total5,
            'get_total6': self._get_total6,
            'get_total7': self._get_total7,
            'get_total8': self._get_total8,
            'get_total9': self._get_total9,
        })
        self.context = context

    def _get_income_indicator(self, data):
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True)])
        ids_remove = []
        for income_id in income_ids:
            if not self._get_type_last_descendant(self.cr, self.uid,
                                                                income_id):
                ids_remove.append(income_id)
        for id_remove in ids_remove:
            income_ids.remove(id_remove)
        income_objs = self.pool.get('df.indicator').browse(self.cr,
                                                        self.uid, income_ids)
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        # ---- Efectos (Letras y Pagares) ------
        effect_ids = self.pool.get('df.treasury.effect').\
                    search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                        ('term_ids', '=', False),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        # ---- Facturas de Ingreso------
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        income_remove_amount_empty = []
        for income_obj in income_objs:
            income_obj.period0 = 0
            income_obj.period1 = 0
            income_obj.period2 = 0
            income_obj.period3 = 0
            income_obj.period4 = 0
            income_obj.period5 = 0
            income_obj.period6 = 0
            income_obj.period7 = 0
            amounts = []
            # ---- Efectos (Letras y Pagares) ------
            if len(effect_ids) != 0:
                income_obj.period0 = self._sum_amount_before(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    0, income_obj.id, data)
                count = 1
                while count < 7:
                    if count == 1:
                        period = self._get_period1(data)
                    elif count == 2:
                        period = self._get_period2(data)
                    elif count == 3:
                        period = self._get_period3(data)
                    elif count == 4:
                        period = self._get_period4(data)
                    elif count == 5:
                        period = self._get_period5(data)
                    elif count == 6:
                        period = self._get_period6(data)
                    if data['form']['start_date_journal']:
                        date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                        "%Y-%m-%d") + relativedelta(days=+count-1)
                    else:
                        date_period = ''
                    amounts.append(self._sum_amount(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    0, income_obj.id,
                                                period, data, year[count], date_period))
                    count += 1
                income_obj.period1 = amounts[0]
                income_obj.period2 = amounts[1]
                income_obj.period3 = amounts[2]
                income_obj.period4 = amounts[3]
                income_obj.period5 = amounts[4]
                income_obj.period6 = amounts[5]
                income_obj.period7 = self._sum_amount_after(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    0, income_obj.id, data)
            # ---- Facturas de Ingreso------
            if len(invoice_ids) != 0:
                income_obj.period0 = self._sum_amount_before(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                    income_obj.period0, income_obj.id, data)
                count = 1
                while count < 7:
                    if count == 1:
                        period = self._get_period1(data)
                    elif count == 2:
                        period = self._get_period2(data)
                    elif count == 3:
                        period = self._get_period3(data)
                    elif count == 4:
                        period = self._get_period4(data)
                    elif count == 5:
                        period = self._get_period5(data)
                    elif count == 6:
                        period = self._get_period6(data)
                    if data['form']['start_date_journal']:
                        date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                        "%Y-%m-%d") + relativedelta(days=+count-1)
                    else:
                        date_period = ''
                    if len(effect_ids) != 0:
                        amounts[count - 1] = self._sum_amount(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amounts[count - 1], income_obj.id,
                                                    period, data, year[count],
                                                    date_period)
                    else:
                        amounts.append(self._sum_amount(self.cr, self.uid,
                                            invoice_ids, 'account.invoice',
                                                    0, income_obj.id,
                                                    period, data, year[count],
                                                    date_period))
                    count += 1
                income_obj.period1 = amounts[0]
                income_obj.period2 = amounts[1]
                income_obj.period3 = amounts[2]
                income_obj.period4 = amounts[3]
                income_obj.period5 = amounts[4]
                income_obj.period6 = amounts[5]
                income_obj.period7 = self._sum_amount_after(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        income_obj.period7, income_obj.id, data)
            income_obj.total = income_obj.period0 + income_obj.period1 + \
                income_obj.period2 + income_obj.period3 + income_obj.period4 +\
                income_obj.period5 + income_obj.period6 + income_obj.period7
            if income_obj.period0 == 0 and income_obj.period1 == 0 and \
                income_obj.period2 == 0 and income_obj.period3 == 0 and \
                income_obj.period4 == 0 and income_obj.period5 == 0 and \
                income_obj.period6 == 0 and income_obj.period7 == 0:
                income_remove_amount_empty.append(income_obj)
        for id_remove_amount_empty in income_remove_amount_empty:
            income_objs.remove(id_remove_amount_empty)
        return income_objs

    def _get_outcome_indicator(self, data):
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True)])
        ids_remove = []
        for outcome_id in outcome_ids:
            if not self._get_type_last_descendant(self.cr, self.uid,
                                                                outcome_id):
                ids_remove.append(outcome_id)
        for id_remove in ids_remove:
            outcome_ids.remove(id_remove)
        outcome_objs = self.pool.get('df.indicator').browse(self.cr,
                                                        self.uid, outcome_ids)
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        # ---- Cartas de Credito ------
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                    search(self.cr, self.uid, [('state', '=', 'pending'),
                                        ('credit_letter_ids', '=', False),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        # ---- Efectos (Letras y Pagares) ------
        effect_ids = self.pool.get('df.treasury.effect').\
                    search(self.cr, self.uid, [('state', '=', 'pending'),
                                        ('term_ids', '=', False),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        # ---- Facturas de Egreso------
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        outcome_remove_amount_empty = []
        for outcome_obj in outcome_objs:
            outcome_obj.period0 = 0
            outcome_obj.period1 = 0
            outcome_obj.period2 = 0
            outcome_obj.period3 = 0
            outcome_obj.period4 = 0
            outcome_obj.period5 = 0
            outcome_obj.period6 = 0
            outcome_obj.period7 = 0
            amounts = []
            # ---- Cartas de Credito ------
            if len(credit_letter_ids) != 0:
                outcome_obj.period0 = self._sum_amount_before(self.cr, self.uid,
                                    credit_letter_ids, 'df.treasury.credit.letter',
                                            0, outcome_obj.id, data)
                count = 1
                while count < 7:
                    if count == 1:
                        period = self._get_period1(data)
                    elif count == 2:
                        period = self._get_period2(data)
                    elif count == 3:
                        period = self._get_period3(data)
                    elif count == 4:
                        period = self._get_period4(data)
                    elif count == 5:
                        period = self._get_period5(data)
                    elif count == 6:
                        period = self._get_period6(data)
                    if data['form']['start_date_journal']:
                        date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                        "%Y-%m-%d") + relativedelta(days=+count-1)
                    else:
                        date_period = ''
                    amounts.append(self._sum_amount(self.cr, self.uid,
                                    credit_letter_ids, 'df.treasury.credit.letter',
                                            0, outcome_obj.id,
                                                    period, data, year[count],
                                                    date_period))
                    count += 1
                outcome_obj.period1 = amounts[0]
                outcome_obj.period2 = amounts[1]
                outcome_obj.period3 = amounts[2]
                outcome_obj.period4 = amounts[3]
                outcome_obj.period5 = amounts[4]
                outcome_obj.period6 = amounts[5]
                outcome_obj.period7 = self._sum_amount_after(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                            0, outcome_obj.id, data)
            # ---- Efectos (Letras y Pagares) ------
            if len(effect_ids) != 0:
                outcome_obj.period0 = self._sum_amount_before(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    outcome_obj.period0, outcome_obj.id, data)
                count = 1
                while count < 7:
                    if count == 1:
                        period = self._get_period1(data)
                    elif count == 2:
                        period = self._get_period2(data)
                    elif count == 3:
                        period = self._get_period3(data)
                    elif count == 4:
                        period = self._get_period4(data)
                    elif count == 5:
                        period = self._get_period5(data)
                    elif count == 6:
                        period = self._get_period6(data)
                    if data['form']['start_date_journal']:
                        date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                        "%Y-%m-%d") + relativedelta(days=+count-1)
                    else:
                        date_period = ''
                    if len(credit_letter_ids) != 0:
                        amounts[count - 1] = self._sum_amount(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                        amounts[count - 1], outcome_obj.id,
                                                    period, data, year[count],
                                                    date_period)
                    else:
                        amounts.append(self._sum_amount(self.cr, self.uid,
                                            effect_ids, 'df.treasury.effect',
                                                0, outcome_obj.id,
                                                    period, data, year[count],
                                                    date_period))
                    count += 1
                outcome_obj.period1 = amounts[0]
                outcome_obj.period2 = amounts[1]
                outcome_obj.period3 = amounts[2]
                outcome_obj.period4 = amounts[3]
                outcome_obj.period5 = amounts[4]
                outcome_obj.period6 = amounts[5]
                outcome_obj.period7 = self._sum_amount_after(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    outcome_obj.period7, outcome_obj.id, data)
            # ---- Facturas de Egreso------
            if len(invoice_ids) != 0:
                outcome_obj.period0 = self._sum_amount_before(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                    outcome_obj.period0, outcome_obj.id, data)
                count = 1
                while count < 7:
                    if count == 1:
                        period = self._get_period1(data)
                    elif count == 2:
                        period = self._get_period2(data)
                    elif count == 3:
                        period = self._get_period3(data)
                    elif count == 4:
                        period = self._get_period4(data)
                    elif count == 5:
                        period = self._get_period5(data)
                    elif count == 6:
                        period = self._get_period6(data)
                    if data['form']['start_date_journal']:
                        date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                        "%Y-%m-%d") + relativedelta(days=+count-1)
                    else:
                        date_period = ''
                    if len(credit_letter_ids) != 0 or len(effect_ids) != 0:
                        amounts[count - 1] = self._sum_amount(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amounts[count - 1], outcome_obj.id,
                                                    period, data, year[count],
                                                    date_period)
                    else:
                        amounts.append(self._sum_amount(self.cr, self.uid,
                                                invoice_ids, 'account.invoice',
                                                0, outcome_obj.id,
                                                    period, data, year[count],
                                                    date_period))
                    count += 1
                outcome_obj.period1 = amounts[0]
                outcome_obj.period2 = amounts[1]
                outcome_obj.period3 = amounts[2]
                outcome_obj.period4 = amounts[3]
                outcome_obj.period5 = amounts[4]
                outcome_obj.period6 = amounts[5]
                outcome_obj.period7 = self._sum_amount_after(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        outcome_obj.period7, outcome_obj.id, data)
            outcome_obj.total = outcome_obj.period0 + outcome_obj.period1 + \
                        outcome_obj.period2 + outcome_obj.period3 + \
                            outcome_obj.period4 + outcome_obj.period5 + \
                                outcome_obj.period6 + outcome_obj.period7
            if outcome_obj.period0 == 0 and outcome_obj.period1 == 0 and \
                outcome_obj.period2 == 0 and outcome_obj.period3 == 0 and \
                outcome_obj.period4 == 0 and outcome_obj.period5 == 0 and \
                outcome_obj.period6 == 0 and outcome_obj.period7 == 0:
                outcome_remove_amount_empty.append(outcome_obj)
        for id_remove_amount_empty in outcome_remove_amount_empty:
            outcome_objs.remove(id_remove_amount_empty)
        return outcome_objs

    def _get_type_last_descendant(self, cr, uid, indicator_id,
                                                             context=None):
        result = {}
        for local in self.pool.get('df.indicator').browse(cr, uid,
                                            [indicator_id], context=context):
            if local.type == 'view':
                list_ids = self.pool.get('df.indicator').search(cr, uid, [
                                ('parent_left', '>', local.parent_left),
                                ('parent_right', '<', local.parent_right),
                                ('type', '=', 'normal')],
                                         context=context)
                if list_ids:
                    result = True
                else:
                    result = False
            else:
                result = True
        return result

    def _get_year_period(self, cr, uid, ids, data, context=None):
        res = []
        list_val = [-1, 0, 1, 2, 3, 4, 5, 6]
        if data['form']['period'] == 'yearly':
            for elemento in list_val:
                res.append(int(datetime.strftime(datetime.today(), '%Y')) +
                                                                    elemento)
        elif data['form']['period'] == 'monthly':
            count = 1
            year = int(datetime.strftime(datetime.today(), '%Y'))
            if self._get_period1(data) == _('January'):
                res.append(year - 1)
            else:
                res.append(year)
            res.append(year)
            while count < 7:
                if int(datetime.strftime(datetime.today(), '%m')) + count > 12:
                    res.append(year + 1)
                else:
                    res.append(year)
                count += 1
        elif data['form']['period'] == 'weekly':
            count = 1
            year = int(datetime.strftime(datetime.today(), '%Y'))
            if self._get_period1(data) == _('Week') + " 1":
                res.append(year - 1)
            else:
                res.append(year)
            res.append(year)
            ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
            while count < 7:
                if int(time.strftime("%W", ttime)) + count + 1 > 52:
                    res.append(year + 1)
                else:
                    res.append(year)
                count += 1
        elif data['form']['period'] == 'journal':
            date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
            for elemento in list_val:
                res.append(date.tm_year)
        return res

    def _sum_amount(self, cr, uid, ids, model, sum_period, indicator_id,
                                period, data, year, date_period, context=None):
        indicator_obj = self.pool.get('df.indicator').browse(cr, uid,
                                                                indicator_id)
        if indicator_obj.type == 'view':
            for child_indicator in indicator_obj.child_ids:
                sum_period = self._sum_amount(self.cr, self.uid,
                                ids, model, sum_period, child_indicator.id,
                                                        period, data, year,
                                                        date_period)
        else:
            objs = self.pool.get(model).browse(self.cr, self.uid, ids)
            for obj in objs:
                in_period = False
                if model == 'account.invoice':
                    due_date = obj.projection_date
                else:
                    due_date = obj.due_date
                if due_date:
                    due_date_time = datetime.strptime(due_date, '%Y-%m-%d')
                    if data['form']['period'] == 'yearly' and \
                                            due_date_time.year == int(period):
                        in_period = True
                    elif data['form']['period'] == 'monthly' and \
                            due_date_time.year == year and \
                        self._get_month_by_integer(due_date_time.month) == \
                                                                        period:
                        in_period = True
                    elif data['form']['period'] == 'weekly'and \
                                                due_date_time.year == year:
                        ttime = time.strptime(due_date, "%Y-%m-%d")
                        weeknum = int(time.strftime("%W", ttime)) + 1
                        week = _('Week') + " " + str(weeknum)
                        if week == period:
                            in_period = True
                    elif data['form']['period'] == 'journal' and \
                        datetime.strptime(due_date, '%Y-%m-%d') == date_period:
                            in_period = True
                if in_period:
                    if model == 'account.invoice':
                        for invoice_line in obj.invoice_line:
                            if obj.type in ['out_invoice', 'out_refund']:
                                if invoice_line.product_id.income_indicator_id.id == indicator_id:
                                    sum_period += invoice_line.price_subtotal
                            elif obj.type in ['in_invoice', 'in_refund']:
                                if invoice_line.product_id.outcome_indicator_id.id == indicator_id:
                                    sum_period += invoice_line.price_subtotal
                    else:
                        for line_id in obj.line_ids:
                            if line_id.indicator_id.id == indicator_id:
                                sum_period += line_id.amount
        return sum_period

    def _sum_amount_before(self, cr, uid, ids, model, sum_period, indicator_id,
                                                    data, context=None):
        indicator_obj = self.pool.get('df.indicator').browse(cr, uid,
                                                                indicator_id)
        if indicator_obj.type == 'view':
            for child_indicator in indicator_obj.child_ids:
                sum_period = self._sum_amount_before(self.cr, self.uid,
                                ids, model, sum_period, child_indicator.id,
                                                                        data)
        else:
            objs = self.pool.get(model).browse(self.cr, self.uid, ids)
            for obj in objs:
                in_period = False
                if model == 'account.invoice':
                    due_date = obj.projection_date
                else:
                    due_date = obj.due_date
                if due_date:
                    if data['form']['period'] == 'yearly' and \
                        datetime.strptime(due_date, '%Y-%m-%d').year < \
                                        int(datetime.strftime(datetime.today(),
                                                                        '%Y')):
                        in_period = True
                    elif data['form']['period'] == 'monthly' and \
                        datetime.strptime(due_date, '%Y-%m-%d').month < \
                                        int(datetime.strftime(datetime.today(),
                                                                        '%m')):
                        in_period = True
                    elif data['form']['period'] == 'weekly':
                        ttime = time.strptime(due_date, "%Y-%m-%d")
                        weeknum = int(time.strftime("%W", ttime)) + 1
                        ttime2 = time.strptime(datetime.strftime(datetime.today(),
                                                                "%d/%m/%y"),
                                                                "%d/%m/%y")
                        period = int(time.strftime("%W", ttime2)) + 1
                        if weeknum < period:
                            in_period = True
                    elif data['form']['period'] == 'journal':
                        date = datetime.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                        if datetime.strptime(due_date, '%Y-%m-%d') < date:
                            in_period = True
                if in_period:
                    if model == 'account.invoice':
                        for invoice_line in obj.invoice_line:
                            if obj.type in ['out_invoice', 'out_refund']:
                                if invoice_line.product_id.income_indicator_id.id == indicator_id:
                                    sum_period += invoice_line.price_subtotal
                            elif obj.type in ['in_invoice', 'in_refund']:
                                if invoice_line.product_id.outcome_indicator_id.id == indicator_id:
                                    sum_period += invoice_line.price_subtotal
                    else:
                        for line_id in obj.line_ids:
                            if line_id.indicator_id.id == indicator_id:
                                sum_period += line_id.amount
        return sum_period

    def _sum_amount_after(self, cr, uid, ids, model, sum_period, indicator_id,
                                                    data, context=None):
        indicator_obj = self.pool.get('df.indicator').browse(cr, uid,
                                                                indicator_id)
        if indicator_obj.type == 'view':
            for child_indicator in indicator_obj.child_ids:
                sum_period = self._sum_amount_after(self.cr, self.uid,
                                ids, model, sum_period, child_indicator.id,
                                                                        data)
        else:
            objs = self.pool.get(model).browse(self.cr, self.uid, ids)
            for obj in objs:
                in_period = False
                if model == 'account.invoice':
                    due_date = obj.projection_date
                else:
                    due_date = obj.due_date
                if due_date:
                    if data['form']['period'] == 'yearly' and \
                        datetime.strptime(due_date, '%Y-%m-%d').year > \
                            int(datetime.strftime(datetime.today(), '%Y')) + 5:
                        in_period = True
                    elif data['form']['period'] == 'monthly':
                        if datetime.strptime(due_date, '%Y-%m-%d').year > \
                            int(datetime.strftime(datetime.today(), '%Y')) + 5:
                            in_period = True
                        elif datetime.strptime(due_date, '%Y-%m-%d').year == \
                            int(datetime.strftime(datetime.today(), '%Y')) + 5:
                            month = int(datetime.strftime(datetime.today(),
                                                                     '%m')) + 5
                            if month > 12:
                                month %= 12
                            if datetime.strptime(due_date, '%Y-%m-%d').month > \
                                                                        month:
                                in_period = True
                    elif data['form']['period'] == 'weekly':
                        if datetime.strptime(due_date, '%Y-%m-%d').year > \
                            int(datetime.strftime(datetime.today(), '%Y')) + 5:
                            in_period = True
                        elif datetime.strptime(due_date, '%Y-%m-%d').year == \
                            int(datetime.strftime(datetime.today(), '%Y')) + 5:
                            ttime = time.strptime(due_date, "%Y-%m-%d")
                            weeknum = int(time.strftime("%W", ttime)) + 1
                            ttime2 = time.strptime(datetime.strftime(datetime.today(),
                                                                "%d/%m/%y"),
                                                                "%d/%m/%y")
                            period = int(time.strftime("%W", ttime2)) + 6
                            if weeknum > period:
                                in_period = True
                    elif data['form']['period'] == 'journal':
                        date = datetime.strptime(str(data['form']['start_date_journal']),
                                        "%Y-%m-%d") + relativedelta(days=+6)
                        if datetime.strptime(due_date, '%Y-%m-%d') > date:
                            in_period = True
                if in_period:
                    if model == 'account.invoice':
                        for invoice_line in obj.invoice_line:
                            if obj.type in ['out_invoice', 'out_refund']:
                                if invoice_line.product_id.income_indicator_id.id == indicator_id:
                                    sum_period += invoice_line.price_subtotal
                            elif obj.type in ['in_invoice', 'in_refund']:
                                if invoice_line.product_id.outcome_indicator_id.id == indicator_id:
                                    sum_period += invoice_line.price_subtotal
                    else:
                        for line_id in obj.line_ids:
                            if line_id.indicator_id.id == indicator_id:
                                sum_period += line_id.amount
        return sum_period

    def _get_period1(self, data):
        period = ''
        if data.get('form', False) and data['form'].get('period', False):
            select = data['form']['period']
            if select == 'journal':
                date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                period = self._get_day_by_integer(date.tm_wday)
            elif select == 'weekly':
                ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
                weeknum = int(time.strftime("%W", ttime)) + 1
                period = _('Week') + " " + str(weeknum)
            elif select == 'monthly':
                period = self._get_month_by_integer(
                                            datetime.strftime(datetime.today(),
                                                              '%m'))
            elif select == 'yearly':
                period = datetime.strftime(datetime.today(), '%Y')
        return period

    def _get_period2(self, data):
        period = ''
        if data.get('form', False) and data['form'].get('period', False):
            select = data['form']['period']
            if select == 'journal':
                date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                if date.tm_wday + 1 > 5:
                    intday = (date.tm_wday + 1) % 5 - 1
                else:
                    intday = date.tm_wday + 1
                period = self._get_day_by_integer(intday)
            elif select == 'weekly':
                ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
                weeknum = int(time.strftime("%W", ttime)) + 2
                if weeknum > 52:
                    weeknum %= 52
                period = _('Week') + " " + str(weeknum)
            elif select == 'monthly':
                month = int(datetime.strftime(datetime.today(),
                                                              '%m')) + 1
                if month > 12:
                    month %= 12
                period = self._get_month_by_integer(month)
            elif select == 'yearly':
                period = int(datetime.strftime(datetime.today(), '%Y')) + 1
        return period

    def _get_period3(self, data):
        period = ''
        if data.get('form', False) and data['form'].get('period', False):
            select = data['form']['period']
            if select == 'journal':
                date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                if date.tm_wday + 2 > 5:
                    intday = (date.tm_wday + 2) % 5 - 1
                else:
                    intday = date.tm_wday + 2
                period = self._get_day_by_integer(intday)
            elif select == 'weekly':
                ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
                weeknum = int(time.strftime("%W", ttime)) + 3
                if weeknum > 52:
                    weeknum %= 52
                period = _('Week') + " " + str(weeknum)
            elif select == 'monthly':
                month = int(datetime.strftime(datetime.today(),
                                                              '%m')) + 2
                if month > 12:
                    month %= 12
                period = self._get_month_by_integer(month)
            elif select == 'yearly':
                period = int(datetime.strftime(datetime.today(), '%Y')) + 2
        return period

    def _get_period4(self, data):
        period = ''
        if data.get('form', False) and data['form'].get('period', False):
            select = data['form']['period']
            if select == 'journal':
                date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                if date.tm_wday + 3 > 5:
                    intday = (date.tm_wday + 3) % 5 - 1
                else:
                    intday = date.tm_wday + 3
                period = self._get_day_by_integer(intday)
            elif select == 'weekly':
                ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
                weeknum = int(time.strftime("%W", ttime)) + 4
                if weeknum > 52:
                    weeknum %= 52
                period = _('Week') + " " + str(weeknum)
            elif select == 'monthly':
                month = int(datetime.strftime(datetime.today(),
                                                              '%m')) + 3
                if month > 12:
                    month %= 12
                period = self._get_month_by_integer(month)
            elif select == 'yearly':
                period = int(datetime.strftime(datetime.today(), '%Y')) + 3
        return period

    def _get_period5(self, data):
        period = ''
        if data.get('form', False) and data['form'].get('period', False):
            select = data['form']['period']
            if select == 'journal':
                date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                if date.tm_wday + 4 > 5:
                    intday = (date.tm_wday + 4) % 5 - 1
                else:
                    intday = date.tm_wday + 4
                period = self._get_day_by_integer(intday)
            elif select == 'weekly':
                ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
                weeknum = int(time.strftime("%W", ttime)) + 5
                if weeknum > 52:
                    weeknum %= 52
                period = _('Week') + " " + str(weeknum)
            elif select == 'monthly':
                month = int(datetime.strftime(datetime.today(),
                                                              '%m')) + 4
                if month > 12:
                    month %= 12
                period = self._get_month_by_integer(month)
            elif select == 'yearly':
                period = int(datetime.strftime(datetime.today(), '%Y')) + 4
        return period

    def _get_period6(self, data):
        period = ''
        if data.get('form', False) and data['form'].get('period', False):
            select = data['form']['period']
            if select == 'journal':
                date = time.strptime(str(data['form']['start_date_journal']),
                                                                    "%Y-%m-%d")
                if date.tm_wday + 5 > 5:
                    if (date.tm_wday + 5) % 5 == 0:
                        intday = 4
                    else:
                        intday = (date.tm_wday + 5) % 5 - 1
                else:
                    intday = date.tm_wday + 5
                period = self._get_day_by_integer(intday)
            elif select == 'weekly':
                ttime = time.strptime(datetime.strftime(datetime.today(),
                                                              "%d/%m/%y"),
                                                              "%d/%m/%y")
                weeknum = int(time.strftime("%W", ttime)) + 6
                if weeknum > 52:
                    weeknum %= 52
                period = _('Week') + " " + str(weeknum)
            elif select == 'monthly':
                month = int(datetime.strftime(datetime.today(),
                                                              '%m')) + 5
                if month > 12:
                    month %= 12
                period = self._get_month_by_integer(month)
            elif select == 'yearly':
                period = int(datetime.strftime(datetime.today(), '%Y')) + 5
        return period

    def _get_balances1(self, data):
        amount = 0
        if data.get('form', False) and data['form'].get('currency_id', False):
            company_id = self.pool.get('res.company').\
                                _company_default_get(self.cr, self.uid,
                                                     False),
            bank_account_ids = self.pool.get('res.partner.bank').search(
                                                       self.cr, self.uid,
                        [('currency', '=', data['form']['currency_id'][0]),
                         ('partner_id', '=', company_id[0])])
            bank_account_objs = self.pool.get('res.partner.bank').browse(
                                                        self.cr, self.uid,
                                                          bank_account_ids)
            for bank_account_obj in bank_account_objs:
                amount += bank_account_obj.finish_balance_book
        return amount

    def _get_total1(self, data):
        balances1 = self._get_balances1(data)
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount_before(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0], data)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount_before(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0], data)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount_before(self.cr, self.uid,
                            credit_letter_ids, 'df.treasury.credit.letter',
                                    0, outcome_ids[0], data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount_before(self.cr, self.uid,
                            effect_ids, 'df.treasury.effect',
                                amount_outcome, outcome_ids[0], data)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount_before(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0], data)
        return balances1 + amount_income - amount_outcome

    def _get_total2(self, data):
        balances = self._get_balances1(data)
        if data['form']['start_date_journal']:
            date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                            "%Y-%m-%d")
        else:
            date_period = ''
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0],
                                            self._get_period1(data),
                                                    data, year[1], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0],
                                            self._get_period1(data),
                                            data, year[1], date_period)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0],
                                                self._get_period1(data), data,
                                                        year[1], date_period)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0],
                                                self._get_period1(data), data,
                                                        year[1], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0],
                                            self._get_period1(data), data,
                                                        year[1], date_period)
        return balances + amount_income - amount_outcome

    def _get_total3(self, data):
        balances = self._get_total2(data)
        if data['form']['start_date_journal']:
            date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                            "%Y-%m-%d") + relativedelta(days=+1)
        else:
            date_period = ''
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0],
                                            self._get_period2(data),
                                                    data, year[2], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0],
                                            self._get_period2(data),
                                            data, year[2], date_period)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0],
                                                self._get_period2(data), data,
                                                        year[2], date_period)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0],
                                                self._get_period2(data), data,
                                                        year[2], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0],
                                            self._get_period2(data), data,
                                                        year[2], date_period)
        return balances + amount_income - amount_outcome

    def _get_total4(self, data):
        balances = self._get_total3(data)
        if data['form']['start_date_journal']:
            date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                            "%Y-%m-%d") + relativedelta(days=+2)
        else:
            date_period = ''
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0],
                                            self._get_period3(data),
                                                    data, year[3], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0],
                                            self._get_period3(data),
                                            data, year[3], date_period)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0],
                                                self._get_period3(data), data,
                                                        year[3], date_period)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0],
                                                self._get_period3(data), data,
                                                        year[3], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0],
                                            self._get_period3(data), data,
                                                        year[3], date_period)
        return balances + amount_income - amount_outcome

    def _get_total5(self, data):
        balances = self._get_total4(data)
        if data['form']['start_date_journal']:
            date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                            "%Y-%m-%d") + relativedelta(days=+3)
        else:
            date_period = ''
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0],
                                            self._get_period4(data),
                                                    data, year[4], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0],
                                            self._get_period4(data),
                                            data, year[4], date_period)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0],
                                                self._get_period4(data), data,
                                                        year[4], date_period)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0],
                                                self._get_period4(data), data,
                                                        year[4], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0],
                                            self._get_period4(data), data,
                                                        year[4], date_period)
        return balances + amount_income - amount_outcome

    def _get_total6(self, data):
        balances = self._get_total5(data)
        if data['form']['start_date_journal']:
            date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                            "%Y-%m-%d") + relativedelta(days=+4)
        else:
            date_period = ''
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0],
                                            self._get_period5(data),
                                                    data, year[5], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0],
                                            self._get_period5(data),
                                            data, year[5], date_period)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0],
                                                self._get_period5(data), data,
                                                        year[5], date_period)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0],
                                                self._get_period5(data), data,
                                                        year[5], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0],
                                            self._get_period5(data), data,
                                                        year[5], date_period)
        return balances + amount_income - amount_outcome

    def _get_total7(self, data):
        balances = self._get_total6(data)
        if data['form']['start_date_journal']:
            date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                            "%Y-%m-%d") + relativedelta(days=+5)
        else:
            date_period = ''
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                0, income_ids[0],
                                            self._get_period6(data),
                                                    data, year[6], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount(self.cr, self.uid,
                                invoice_ids, 'account.invoice',
                                amount_income, income_ids[0],
                                            self._get_period6(data),
                                            data, year[6], date_period)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0],
                                                self._get_period6(data), data,
                                                        year[6], date_period)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0],
                                                self._get_period6(data), data,
                                                        year[6], date_period)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount(self.cr, self.uid,
                            invoice_ids, 'account.invoice',
                                amount_outcome, outcome_ids[0],
                                            self._get_period6(data), data,
                                                        year[6], date_period)
        return balances + amount_income - amount_outcome

    def _get_total8(self, data):
        balances = self._get_balances1(data)
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = self._sum_amount_after(self.cr, self.uid,
                                            effect_ids, 'df.treasury.effect',
                                                0, income_ids[0], data)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_income = self._sum_amount_after(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_income, income_ids[0], data)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount_after(self.cr, self.uid,
                                credit_letter_ids, 'df.treasury.credit.letter',
                                        0, outcome_ids[0], data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount_after(self.cr, self.uid,
                                effect_ids, 'df.treasury.effect',
                                    amount_outcome, outcome_ids[0], data)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        amount_outcome = self._sum_amount_after(self.cr, self.uid,
                                            invoice_ids, 'account.invoice',
                                    amount_outcome, outcome_ids[0], data)
        return balances + amount_income - amount_outcome

    def _get_total9(self, data):
        balances = self._get_balances1(data)
        income_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('income', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, income_ids, data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'confirmed'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_income = 0
        if len(effect_ids) != 0:
            amount_income = self._sum_amount_before(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    amount_income, income_ids[0], data)
            count = 1
            while count < 7:
                if count == 1:
                    period = self._get_period1(data)
                elif count == 2:
                    period = self._get_period2(data)
                elif count == 3:
                    period = self._get_period3(data)
                elif count == 4:
                    period = self._get_period4(data)
                elif count == 5:
                    period = self._get_period5(data)
                elif count == 6:
                    period = self._get_period6(data)
                if data['form']['start_date_journal']:
                    date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                    "%Y-%m-%d") + relativedelta(days=+count-1)
                else:
                    date_period = ''
                amount_income = self._sum_amount(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                    amount_income, income_ids[0],
                                            period, data, year[count], date_period)
                count += 1
            amount_income = self._sum_amount_after(self.cr, self.uid,
                                                effect_ids, 'df.treasury.effect',
                                                amount_income, income_ids[0], data)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['out_invoice', 'out_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        if len(invoice_ids) != 0:
            amount_income = self._sum_amount_before(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_income, income_ids[0], data)
            count = 1
            while count < 7:
                if count == 1:
                    period = self._get_period1(data)
                elif count == 2:
                    period = self._get_period2(data)
                elif count == 3:
                    period = self._get_period3(data)
                elif count == 4:
                    period = self._get_period4(data)
                elif count == 5:
                    period = self._get_period5(data)
                elif count == 6:
                    period = self._get_period6(data)
                if data['form']['start_date_journal']:
                    date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                    "%Y-%m-%d") + relativedelta(days=+count-1)
                else:
                    date_period = ''
                amount_income = self._sum_amount(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_income, income_ids[0],
                                            period, data, year[count], date_period)
                count += 1
            amount_income = self._sum_amount_after(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_income, income_ids[0], data)
        outcome_ids = self.pool.get('df.indicator').search(self.cr, self.uid,
                                      [('outcome', '=', True),
                                       ('parent_id', '=', False)])
        year = self._get_year_period(self.cr, self.uid, outcome_ids, data)
        credit_letter_ids = self.pool.get('df.treasury.credit.letter').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('credit_letter_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        amount_outcome = 0
        if len(credit_letter_ids) != 0:
            amount_outcome = self._sum_amount_before(self.cr, self.uid,
                                    credit_letter_ids, 'df.treasury.credit.letter',
                                        amount_outcome, outcome_ids[0], data)
            count = 1
            while count < 7:
                if count == 1:
                    period = self._get_period1(data)
                elif count == 2:
                    period = self._get_period2(data)
                elif count == 3:
                    period = self._get_period3(data)
                elif count == 4:
                    period = self._get_period4(data)
                elif count == 5:
                    period = self._get_period5(data)
                elif count == 6:
                    period = self._get_period6(data)
                if data['form']['start_date_journal']:
                    date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                    "%Y-%m-%d") + relativedelta(days=+count-1)
                else:
                    date_period = ''
                amount_outcome = self._sum_amount(self.cr, self.uid,
                                    credit_letter_ids, 'df.treasury.credit.letter',
                                            amount_outcome, outcome_ids[0],
                                            period, data, year[count], date_period)
                count += 1
            amount_outcome = self._sum_amount_after(self.cr, self.uid,
                                    credit_letter_ids, 'df.treasury.credit.letter',
                                            amount_outcome, outcome_ids[0], data)
        effect_ids = self.pool.get('df.treasury.effect').\
                        search(self.cr, self.uid, [('state', '=', 'pending'),
                                            ('term_ids', '=', False),
                                            ('currency_id', '=',
                                              data['form']['currency_id'][0])])
        if len(effect_ids) != 0:
            amount_outcome = self._sum_amount_before(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                        amount_outcome, outcome_ids[0], data)
            count = 1
            while count < 7:
                if count == 1:
                    period = self._get_period1(data)
                elif count == 2:
                    period = self._get_period2(data)
                elif count == 3:
                    period = self._get_period3(data)
                elif count == 4:
                    period = self._get_period4(data)
                elif count == 5:
                    period = self._get_period5(data)
                elif count == 6:
                    period = self._get_period6(data)
                if data['form']['start_date_journal']:
                    date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                    "%Y-%m-%d") + relativedelta(days=+count-1)
                else:
                    date_period = ''
                amount_outcome = self._sum_amount(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                        amount_outcome, outcome_ids[0],
                                            period, data, year[count], date_period)
                count += 1
            amount_outcome = self._sum_amount_after(self.cr, self.uid,
                                    effect_ids, 'df.treasury.effect',
                                        amount_outcome, outcome_ids[0], data)
        invoice_ids = self.pool.get('account.invoice').\
                    search(self.cr, self.uid, [('state', '=', 'open'),
                            ('type', 'in', ['in_invoice', 'in_refund']),
                                        ('currency_id', '=',
                                          data['form']['currency_id'][0])])
        if len(invoice_ids) != 0:
            amount_outcome = self._sum_amount_before(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_outcome, outcome_ids[0], data)
            count = 1
            while count < 7:
                if count == 1:
                    period = self._get_period1(data)
                elif count == 2:
                    period = self._get_period2(data)
                elif count == 3:
                    period = self._get_period3(data)
                elif count == 4:
                    period = self._get_period4(data)
                elif count == 5:
                    period = self._get_period5(data)
                elif count == 6:
                    period = self._get_period6(data)
                if data['form']['start_date_journal']:
                    date_period = datetime.strptime(str(data['form']['start_date_journal']),
                                                    "%Y-%m-%d") + relativedelta(days=+count-1)
                else:
                    date_period = ''
                amount_outcome = self._sum_amount(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_outcome, outcome_ids[0],
                                            period, data, year[count], date_period)
                count += 1
            amount_outcome = self._sum_amount_after(self.cr, self.uid,
                                    invoice_ids, 'account.invoice',
                                        amount_outcome, outcome_ids[0], data)
        return balances + amount_income - amount_outcome

    def _get_day_by_integer(self, data):
        if int(data) == 0:
            return _('Monday')
        elif int(data) == 1:
            return _('Tuesday')
        elif int(data) == 2:
            return _('Wednesday')
        elif int(data) == 3:
            return _('Thursday')
        elif int(data) == 4:
            return _('Friday')
        elif int(data) == 5:
            return _('Saturday')
        elif int(data) == 6:
            return _('Sunday')

    def _get_month_by_integer(self, data):
        if int(data) == 1:
            return _('January')
        elif int(data) == 2:
            return _('February')
        elif int(data) == 3:
            return _('March')
        elif int(data) == 4:
            return _('April')
        elif int(data) == 5:
            return _('May')
        elif int(data) == 6:
            return _('June')
        elif int(data) == 7:
            return _('July')
        elif int(data) == 8:
            return _('August')
        elif int(data) == 9:
            return _('September')
        elif int(data) == 10:
            return _('October')
        elif int(data) == 11:
            return _('November')
        elif int(data) == 12:
            return _('December')


report_sxw.report_sxw('report.df_cash_flow', 'df.finance.document',
                  'addons/df_cash_flow/report/cash_flow.rml',
                  parser=df_cash_flow, header='internal landscape')
