from osv import osv
from osv import fields
from osv import orm
from lxml import etree
from datetime import datetime
from tools.translate import _

"""Different documents of finance area."""

DOCUMENT_GROUP = {
                  'bank': [
                           'surcharge',
                           'banking_commission',
                           'adjustment',
                           'automated_payments',
                           'automated_charges'
                   ],
                  'cash': [
                           'cash_income_receipt',
                           'check_income_receipt',
                           'advanced_traveler_payment',
                           'petty_payment_voucher',
                           'check_deposit',
                           'cash_deposit',
                           'advanced_petty_payment',
                           'reimbursement'
                   ],
                  'treasury': [
                               'check',
                               'transfer',
                               'change_letter',
                               'be_payment',
                               'onat_model',
                               'liquidity_letter',
                               'credit_letter'
                   ]
}


class df_distribution(osv.osv):
    """
    This class model amount distributions. The amount distribution is used
    for the company to distribute amount among their sub companies.
    
    company_id: type many2one, The company.
    date: type date, Date of the distribution.
    date_ghost: type date.
    finance_document_id: type many2one, Finance document to which the
                                        distribution is apply.
    amount_doc: type related.
    amount_to_be_cv: type float, Amount remaining to
                                apply distribution.
    distributioned_amount: type float, Total amount of the distribution
                                        applied to the selected document.
    distribution_line_ids: type one2many.
    distribution: type boolean, Specifies if you are doing a distribution
                                 operation.
    has_cv: type boolean.
    state: type function(selection).
    cv_amount: type function(float).
    nature: type related(char).
    currency: type related(char).
    company_bank_account_id': type many2one, Bank account of the document
                                 to which will be applied the distribution.
    
    _date_constraint: There are lines with date before to the distribution
                     date.
    _document_constraint: This document has an open distribution.
    _line_constraint: The distribution should have detail lines.
    _check_unique_line: The relation of the fields date, client/supplier, '
                          indicator and analytic account most be unique.
    """

    _name = "df.distribution"
    _rec_name = 'date'
    _description = 'Module distribution'

    def _data_compute(self, cr, uid, document, context=None):
        """This function _data_compute: Return the difference between financial 
        document's amount and distribution's amount, distribution's amount and 
        return true if the financial document selected is related with at least
        one distribution document else return false.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param document: document object,
        @param context: context arguments, like lang, time zone,
        @return: Returns three values: float value different between document
        amount and the result variable, float value result variable and bool
        value has_cv variable."""

        if context is None:
            context = {}
        result = 0.00
        distributions_ids = self.search(cr, uid,
                    [('finance_document_id', '=', document.id)],
                     context=context)
        has_cv = True if distributions_ids else False
        for cv in self.browse(cr, uid, distributions_ids, context):

            for line in cv.distribution_line_ids:
                result = result + line.amount
        return document.amount - result, result, has_cv

    def onchange_data(self, cr, uid, ids, finance_document_id,
                  company_bank_account_id, date, distribution, context=None):
        """This function onchange_data: Set values to the fields date, 
        date_gost, amount_doc, distribution_line_ids, amount_to_be_cv, 
        distributioned_amount, and has_cv. Set the domain to the fields
        distribution_line_ids and finance_document_id. Set finance_document_id
        value to context.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param finance_document_id: the related finance document id,
        @param company_bank_account_id: the company bank account id,
        @param date: the date document was create, 
        @param distribution: the distribution bool value. Always is True,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields,
        the domains of the affected fields and the context values."""
        
        if context is None:
            context = {}
        res = {}
        domain = {}
        context.update({'finance_document_id': finance_document_id})
        if finance_document_id:
            doc_obj = self.pool.get('df.finance.document').browse(cr, uid,
                                                          finance_document_id,
                                                          context=context)
            if date:
                state_date = date
                for state in doc_obj.state_historic_ids:
                    if state.state_key == 'processed':
                        state_date = state.state_date
                        break
                doc_processed_date = datetime.strptime(state_date, '%Y-%m-%d')
                distribution_date = datetime.strptime(date, '%Y-%m-%d')
                if distribution_date < doc_processed_date:
                    res['date'] = doc_processed_date
                    res['date_ghost'] = doc_processed_date
            res['amount_doc'] = doc_obj.amount
            res['distribution_line_ids'] = None
            res['amount_to_be_cv'], \
            res['distributioned_amount'], \
            res['has_cv'] = \
                        self._data_compute(cr, uid, doc_obj, context=context)
            domain['distribution_line_ids'] = \
                    ('distribution_line_ids.indicator_id.type', '=', 'normal')
            if not company_bank_account_id:
                res['company_bank_account_id'] = doc_obj.\
                                                    company_bank_account_id.id
                domain['finance_document_id'] = ('company_bank_account_id',
                                                 '=', company_bank_account_id)
        return {'value': res, 'domain': domain, 'context': context}

    def lines_onchange(self, cr, uid, ids, lines, doc_amount, cved_amount,
                                                                context=None):
        """This function  lines_onchange: Set values to the fields 
        amount_to_be_cv and cv_amount.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: document object ids,
        @param lines: the lines was changed,
        @param doc_amount: the amount of the distribution,
        @param cved_amount: the amount was distributed, 
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields,
        the domains of the affected fields and warning dictionary."""

        if context is None:
            context = {}
        values = {}
        domain = {}
        warning = {}
        cv_amount = 0.00
        line_model = self.pool.get('df.distribution.line')

        for line in lines:
            if line[0] in [0, 1] and 'amount' in line[2]:
                cv_amount = cv_amount + line[2]['amount']

            elif line[0] == 4 or (line[0] == 1 \
                                            and 'amount' not in line[2]):
                cv_amount = cv_amount + line_model.browse(cr, uid, line[1],
                                            context=context).amount
            if line[0] in [1]:
                line_model.write(cr, uid, line[1], line[2], context=context)

        values['amount_to_be_cv'] = doc_amount - cved_amount - cv_amount
        values['cv_amount'] = cv_amount
        return {'value': values, 'domain': domain, 'warning': warning}

    def _document_domain(self, cr, uid, date, company_id, distribution,
                                        company_bank_account_id, context=None):
        """This function  _document_domain: Build a domain statement to be 
        applied to finance document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param date: the date of the distribution,
        @param company_id: the company id,
        @param distribution: the distribution object,
        @param company_bank_account_id: the company bank account id, 
        @param context: context arguments, like lang, time zone
        @return: Returns a list of tuples that build a domain structure."""

        if context is None:
            context = {}
        hist_model = self.pool.get('df.finance.state.historic')
        hist_ids = hist_model.search(cr, uid, [
                    ('state_date', '<=', datetime.strptime(date, '%Y-%m-%d')),
                    ('state_key', 'in', ['processed'])],
                                        context=context)
        doc_ids = {}
        for hist in hist_model.browse(cr, uid, hist_ids, context=context):
            hist_date = datetime.strptime(hist.state_date, '%Y-%m-%d')
            if hist.finance_document_id.id not in doc_ids or \
                            doc_ids[hist.finance_document_id.id] < hist_date:
                doc_ids[hist.finance_document_id.id] = hist_date

        is_distribution = ['distribution', False] if distribution \
                                                else ['distribution', False]
        cv_state = ['available', False]

        domain = [('state', 'in', ['processed']),
                    ('amount_to_cv', '>', 0),
                    ('cv_state', 'in', cv_state),
                    ('is_distribution', 'in', is_distribution),
                    ('id', 'in', doc_ids.keys()),
                    ('nature', '=', context.get('nature', '')),
                    ('company_id', '=', company_id)
                  ]
        if not distribution:
            domain.extend([('currency_id', '!=', self.pool.get('res.company').\
                            browse(cr, uid, company_id, context=context).\
                            currency_id.id)])
        if company_bank_account_id:
            domain.extend([('company_bank_account_id', '=',
                                company_bank_account_id)])
        return domain

    def onchange_account(self, cr, uid, ids, company_bank_account_id, date,
                                            finance_document_id, company_id,
                                            distribution, context=None):
        """This function  onchange_account: Set None to finance_document_id 
        field if the selected company bank account is different to the 
        financial documents. Set a domain build calling the method:
        _document_domain.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param company_bank_account_id: the company bank account id,
        @param date: the date distribution was created,
        @param finance_document_id: the associated finance document id, 
        @param company_id: the company id,
        @param distribution: the distribution object,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields,
        the domains of the affected fields."""

        if context is None:
            context = {}
        value = {}
        domain = self._document_domain(cr, uid, date, company_id, distribution,
                                       company_bank_account_id, context)
        if finance_document_id:
            doc_obj = self.pool.get('df.finance.document').browse(cr, uid,
                                                          finance_document_id,
                                                          context=context)
            if doc_obj.company_bank_account_id.id != company_bank_account_id:
                value['finance_document_id'] = None

        return {'value': value, 'domain': {'finance_document_id': domain},
                                                        'context': context}

    def dist_onchange(self, cr, uid, ids, date, company_id, distribution,
                company_bank_account_id, finance_document_id, context=None):
        """This function  dist_onchange: Clean the values of the fields distribution_line_ids,
        company_bank_account_id, finance_document_id and set domains to the
        fields finance_document_id calling the method: _document_domain and
        company_bank_account_id calling the method: _account_domain.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param company_bank_account_id: the company bank account id,
        @param date: the date distribution was created,
        @param finance_document_id: the associated finance document id, 
        @param company_id: the company id,
        @param distribution: the distribution object,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields,
        the domains of the affected fields."""

        if context is None:
            context = {}
        values = {}
        values['distribution_line_ids'] = None
        domain = self._document_domain(cr, uid, date, company_id, distribution,
                        company_bank_account_id, context)
        account_domain = self._account_domain(cr, uid, company_id,
                                              distribution, context=context)

        if company_bank_account_id and company_bank_account_id not in\
                            self.pool.get('res.partner.bank').search(cr, uid,
                                            account_domain, context=context):
            values['company_bank_account_id'] = ''

        if finance_document_id and finance_document_id not in\
                            self.pool.get('df.finance.document').search(cr,
                                                uid, domain, context=context):
            values['finance_document_id'] = ''

        return {'value': values,
                'domain': {'finance_document_id': domain,
                           'company_bank_account_id': account_domain},
                'context': context}

    def date_onchange(self, cr, uid, ids, before, lines, date, doc, company_id,
                       distribution, company_bank_account_id, context=None):
        """This function  date_onchange: Set value to date field and verify 
        that the processed date of the financial document is less than the
        distribution date. Verify that the date of all distribution lines are
        greater than the selected financial document processed date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param before: the date before is changed,
        @param lines: list of distributions lines,
        @param date: the date distribution was created,
        @param doc: The related document object,
        @param company_id: the company id,
        @param distribution: the distribution object,
        @param company_bank_account_id: the company bank account id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields,
        the domains of the affected fields, the context and the warnings."""

        if context is None:
            context = {}

        value = {}
        warning = {}
        error = False
        if date:
            distribution_date = datetime.strptime(date, '%Y-%m-%d')
            if doc:
                hist_model = self.pool.get('df.finance.state.historic')
                hist_ids = hist_model.search(cr, uid, [
                                        ('finance_document_id', '=', doc),
                                        ('state_key', 'in', ['processed'])
                                        ],
                                        context=context)
                last_processed_date = None
                for hist in hist_model.browse(cr, uid, hist_ids,
                                                            context=context):
                    hist_date = datetime.strptime(hist.state_date, '%Y-%m-%d')
                    if last_processed_date is None or \
                                        hist_date > last_processed_date:
                        last_processed_date = hist_date

                if distribution_date < last_processed_date:
                    if not lines:
                        value['finance_document_id'] = ''
                    else:
                        value['date'] = before

                    warning['title'] = _("Error")
                    warning['message'] = _("The distribution date can not be "
                            "before of the document processed date")

            for line in lines:
                if line[0] != 4 and 'line_date' in line[2]:
                    line_date = datetime.strptime(line[2]['line_date'],
                                                                '%Y-%m-%d')
                else:
                    line_date = datetime.strptime(
                        self.pool.get('df.distribution.line').browse(cr,
                        uid, line[1], context=context).line_date,
                        '%Y-%m-%d')
                if line_date < distribution_date:
                    warning['title'] = _('Error')
                    warning['message'] = _("There are lines with"
                        " date before to the distribution date."),
                    value['date'] = before
                    error = True
                    break

        if not error:
            value['date_ghost'] = date
        domain = self._document_domain(cr, uid, date, company_id, distribution,
                                            company_bank_account_id, context)
        return {'value': value,
                'domain': {'finance_document_id': domain},
                'warning': warning,
                'context': context}

    def _account_domain(self, cr, uid, company_id, distribution,
                                                            context=None):
        """This function  _account_domain: Build a domain to be used for the
        bank accounts.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param company_id: the company id,
        @param distribution: the distribution object,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of tuples that build a domain structure."""

        if context is None:
            context = {}
        account_domain = [
               ('partner_id', '=', self.pool.get('res.company').browse(cr,
                        uid, company_id, context=context).partner_id.id)
            ]

        if not distribution:
            account_domain.extend([('currency', '!=',
                            self.pool.get('res.company').\
                            browse(cr, uid, company_id, context=context).\
                            currency_id.id)
                        ])
        return account_domain

    def onchange_company_data(self, cr, uid, ids, company_id, distribution,
                                company_bank_account_id, date, context=None):
        """This function  onchange_company_data: Create a domain to fields
        company_bank_account_id calling the method: _account_domain and
        finance_document_id calling the method _document_domain.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param company_id: the company id,
        @param distribution: the distribution object,
        @param company_bank_account_id: the company bank account id,
        @param date: the date distribution was created,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains domains of the affected
        fields."""

        if context is None:
            context = {}

        account_domain = self._account_domain(cr, uid, company_id,
                                              distribution, context=context)

        document_domain = self._document_domain(cr, uid, date, company_id,
                                distribution, company_bank_account_id, context)

        return {'domain': {'company_bank_account_id': account_domain,
                           'finance_document_id': document_domain
                           }}

    def date_constraint(self, cr, uid, ids, context=None):
        """This function  date_constraint: Check the line date is greater than
        the distribution date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @return: Returns True if the restrict pass else False."""

        if context is None:
            context = {}
        distribution_list = self.browse(cr, uid, ids, context=context)
        for distribution in distribution_list:
            for line in distribution.distribution_line_ids:
                distribution_date = datetime.strptime(distribution.date,
                                         '%Y-%m-%d')
                line_date = datetime.strptime(line.line_date, '%Y-%m-%d')
                if line_date < distribution_date:
                    return False
        return True

    def document_constraint(self, cr, uid, ids, context=None):
        """This function  document_constraint: Check the document hasn't an
        opened distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @return: Returns True if the restrict pass else False."""

        if context is None:
            context = {}
        for cv in self.browse(cr, uid, ids, context=context):
            cv_ids = self.search(cr, uid, [
                    ('finance_document_id', '=', cv.finance_document_id.id),
                    ('state', '!=', 'closed')],
                    context=context)
            cv_ids.remove(cv.id)
            if cv_ids:
                return False
        return True

    def line_constraint(self, cr, uid, ids, context=None):
        """This function  line_constraint: Check distribution has at least a
        detail line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the restrict pass else False."""

        if context is None:
            context = {}
        for cv in self.browse(cr, uid, ids, context=context):
            if not cv.distribution_line_ids:
                return False
        return True

    def _distribution_state(self, cr, uid, ids, field_name, args=None,
                                                                context=None):
        """This function  _distribution_state: Change the distribution 
        state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for cv in self.browse(cr, uid, ids, context=context):
            if not context.get('close_button', False):
                state = False
                for cv_line in cv.distribution_line_ids:
                    if cv_line.state != "paid":
                        state = 'draft'
                        break
                if not state:
                    state = 'valid'
            else:
                state = 'closed'
            res[cv.id] = state
        return res

    def _distribution_amount(self, cr, uid, ids, field_name, args=None,
                                                                context=None):
        """This function  _distribution_amount: Calculate the distributed
        amount sum all detail lines related with the current distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for cv in self.browse(cr, uid, ids, context=context):
            cv_amount = 0.00
            for cv_line in cv.distribution_line_ids:
                cv_amount = cv_amount + cv_line.amount
            res[cv.id] = cv_amount
        return res

    def _cv_line_state_change(self, cr, uid, ids, context=None):
        """This function  _cv_line_state_change: Is execute when an order 
        change. True when the order that changed is related with the current
        distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for order in self.browse(cr, uid, ids, context=context):
            pool_order_delegate = self.pool. \
                    get('df.distribution.order.delegation')
            order_delegate_id = pool_order_delegate. \
                            search(cr, uid,
                                   [('inherit_order_id', '=', order.id)],
                                                            context=context)
            if order_delegate_id:
                ord_delg = pool_order_delegate. \
                         browse(cr, uid, order_delegate_id[0], context=context)
                if ord_delg.distribution_line_order_id:
                    for cv_line in ord_delg.distribution_line_order_id.\
                                                        distribution_line_ids:
                        if cv_line.order_id.id == ord_delg.id:
                            res[ord_delg.distribution_line_order_id.id] = True
        return res.keys()

    def _cv_request_state_change(self, cr, uid, ids, context=None):
        """This function  _cv_request_state_change: Is execute when a request 
        change. True when the request that changed is related with the current
        distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for request in self.browse(cr, uid, ids, context=context):
            pool_request_delegate = self.pool. \
                    get('df.distribution.request.delegation')
            request_delegate_id = pool_request_delegate. \
                            search(cr, uid,
                                   [('inherit_request_id', '=', request.id)],
                                                            context=context)
            if request_delegate_id:
                req_delg = pool_request_delegate. \
                         browse(cr, uid, request_delegate_id[0],
                                context=context)
                if req_delg.distribution_line_request_id:
                    for cv_line in req_delg.distribution_line_request_id.\
                                                        distribution_line_ids:
                        if cv_line.request_id.id == req_delg.id:
                            res[req_delg. \
                                distribution_line_request_id.id] = True
        return res.keys()

    def _cv_state_change(self, cr, uid, ids, context=None):
        """This function _cv_state_change: Return the ids of the distributions
        are changed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns list of ids."""

        if context is None:
            context = {}
        return ids

    def _check_unique_line(self, cr, uid, ids, context=None):
        """This function  _check_unique_line: Check not exist more than one 
        distribution line with the same: partner, financial indicator and 
        analytic account.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if pass restriction, else False."""

        if context is None:
            context = {}
        for cv in self.browse(cr, uid, ids, context=context):
            cv_lines = cv.distribution_line_ids

            for i in range(len(cv_lines) - 1):
                for j in range(i + 1, len(cv_lines)):
                    if datetime.strptime(cv_lines[i].line_date,
                                                            '%Y-%m-%d') ==\
                            datetime.strptime(cv_lines[j].line_date,
                                                            '%Y-%m-%d')\
                        and cv_lines[i].partner_id.id ==\
                                                cv_lines[j].partner_id.id\
                        and cv_lines[i].indicator_id.id ==\
                                                cv_lines[j].indicator_id.id\
                        and cv_lines[i].analytic_id.id ==\
                                                cv_lines[j].analytic_id.id:

                        return False
        return True

    _columns = {
                'company_id':
                    fields.many2one('res.company', 'Company', invisible=True,
                                    help="My company"),
                'date':
                    fields.date('Date', required=True,
                                            help="Date of the distribution"),
                'date_ghost':
                    fields.date('', invisible=True),
                'finance_document_id':
                    fields.many2one('df.finance.document', 'Finance document',
                                    required=True,
                                    help="Finance document to which the "
                                        "distribution is apply"),
                'amount_doc':
                    fields.related('finance_document_id',
                                           'amount',
                                            type='float',
                                            string="Document amount",
                                            readonly=True),
                'amount_to_be_cv': fields.float('Amount remaining ',
                                            readonly=True,
                                            help="Amount remaining to "
                                            "apply distribution"),
                'distributioned_amount': fields.float(
                        'Amount in distribution',
                        readonly=True,
                        help="Total amount of the distribution "
                                        "applied to the selected document"),
                'distribution_line_ids': fields.one2many(
                                                    'df.distribution.line',
                                                    'counter_value_id',
                                                    'Lines',
                                                    ondelete='cascade'),
                'distribution': fields.boolean('Distribution', invisible=True,
                                                help="Specifies"
                                " if you are doing a distribution operation"),
                'has_cv': fields.boolean('Distribution', invisible=True),
                'state': fields.function(_distribution_state,
                                            method=True,
                                            string='State',
                                            type='selection',
                                            selection=[
                                                   ('draft', _('Open')),
                                                   ('valid',
                                                        _('Valid')),
                                                   ('closed',
                                                        _('Closed')),
                                                   ('paid', _('Completed')),
                                            ],
                                    store={'df.payment.order':
                                                       (_cv_line_state_change,
                                                        ['state'], 20),
                                           'df.payment.request':
                                                  (
                                                  _cv_request_state_change,
                                                    ['state'], 10),
                                                   'df.distribution':
                                                       (_cv_state_change,
                                                        ['state'], 20),
                                                      },
                                            readonly=True),

                'cv_amount': fields.function(_distribution_amount,
                                    method=True,
                                    string='distribution amount',
                                    type='float',
                                    store=True,),

                'nature': fields.related('finance_document_id',
                                                'nature',
                                                type='char',
                                                string="Nature"),
                'currency': fields.related('finance_document_id',
                                           'partner_bank_account_id',
                                            'currency',
                                            'name',
                                            type='char',
                                            string="Currency"),
                'company_bank_account_id':
                    fields.many2one('res.partner.bank',
                                'Company bank account',
                                help="Bank account of the document"
                                " to which will be applied the distribution"),


            }
    _constraints = [(date_constraint,
                 _("There are lines with date before to"
                                        " the distribution date."),
                 ['date']),
                (document_constraint,
                 _("This document has an open distribution."),
                 ['finance_document_id']),
                (line_constraint,
                 _("The distribution should have detail lines."),
                 ['distribution_line_ids']),
                (_check_unique_line,
                _('The relation of the fields date, client/supplier, '
                      'indicator and analytic account most be unique.'),
                ['distribution_line_ids']),
                ]

    _defaults = {
                'date': fields.date.context_today,
                'state': 'draft',
                'company_id': lambda s, cr, uid,
                            c: s.pool.get('res.company').\
                                _company_default_get(cr, uid,
                                                     'df.finance.document',
                                                     context=c),
                 'distribution': True
                }

    def create(self, cr, uid, values, context=None):
        """This function  create: Check than the distribution amount is not
        greater than the document amount.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param values: A dictionary with the values of the new record,
        @param context: context arguments, like lang, time zone
        @return: Returns the id of the new record created."""

        if context is None:
            context = {}
        if not values['amount_to_be_cv'] < 0:
            return super(df_distribution, self).create(cr, uid, values,
                                                     context=context)
        else:
            raise osv.except_osv(_("Error"),
                    _("The distributions amount is bigger than the amount"
                                                        " of the document."))

    def write(self, cr, uid, ids, values, context=None):
        """This function write: Set draft state to distribution and check 
        amount_to_be_cv is greater than zero.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param values: A dictionary that contents the fields was modified,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of fields to be modified."""

        if context is None:
            context = {}
        if 'distribution_line_ids' in values:
            for line in self.browse(cr, uid, ids[0], context=context). \
                distribution_line_ids:
                if line.state in ['draft', 'ordered'] and \
                     'state' not in values:
                    values['state'] = 'draft'
        if 'amount_to_be_cv' in values and values['amount_to_be_cv'] < 0:
                raise osv.except_osv(_("Error"),
                    _("The distributions amount is bigger than the amount"
                     " of the document."))
        return super(df_distribution, self).write(cr, uid,
                                                        ids, values, context)

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Delete the distributions are in draft state. 
        If the current distribution has a detail line in other state that is 
        not draft or unsaved then the distribution can't not be deleted.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids to be unlinked."""

        if context is None:
            context = {}
        doc_ids = []

        for cv in self.browse(cr, uid, ids, context=context):
            if cv.state != 'draft':
                raise osv.except_osv(_("Error"),
                _("You can not delete the distribution in this state."))
            for cvl in cv.distribution_line_ids:
                if cvl.state not in ['draft', 'unsaved']:
                    raise osv.except_osv(_("Error"),
                _("You can not delete the distribution because there is at "
            "least a order or a request associated with this distribution."))
            doc_ids.append(cv.finance_document_id.id)

        res = super(df_distribution, self).\
                                        unlink(cr, uid, ids, context=context)
        if res:
            self.pool.get('df.finance.document').write(cr, uid, doc_ids,
                                {'cv_state': 'available'},
                                context=context)
        return res

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """This function  fields_view_get: Configuring form view depending of 
        the nature of the financial document selected.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param view_id: the id of the view loaded,
        @param view_type: the type of the view loaded, 
        @param context: context arguments, like lang, time zone,
        @param toolbar: contains a list of reports, wizards, and links related
        to current model,
        @param submenu: Deprecated,
        @return: Returns architecture of the view."""

        if context is None:
            context = {}
        res = super(df_distribution, self).fields_view_get(cr, uid,
                                                            view_id, view_type,
                                                            context=context,
                                                            toolbar=toolbar,
                                                            submenu=submenu)
        if view_type == 'form':
            line = etree.XML(res['arch'])

            nodes_distribution = line.xpath("/tree[@string='Data']")
            for node in nodes_distribution:
                    node.set('string', _("Supplier") if context.get('nature',
                                        'credit') == 'credit' else _("Client"))
                    orm.setup_modifiers(node, None, context=context,
                                                    in_tree_view=False)

            res['arch'] = etree.tostring(line)
        return res

    def distribution_draft(self, cr, uid, ids, context=None):
        """This function  distribution_draft: Change the distribution state 
        to draft.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        self.write(cr, uid, ids, {'state': 'draft'})
        return True

    def distribution_valid(self, cr, uid, ids, context=None):
        """This function  distribution_valid: Change the distribution state 
        to valid.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        self.write(cr, uid, ids, {'state': 'valid'})
        return True

    def distribution_closed(self, cr, uid, ids, context=None):
        """This function  distribution_closed: Change the distribution state 
        to closed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns True if the state was written."""

        if context is None:
            context = {}
        context.update({'close_button': True})
        self.write(cr, uid, ids, {'state': 'closed'}, context=context)
        return True

    def distribution_to_order(self, cr, uid, ids, context=None):
        """This function  distribution_to_order: Calling the prepare_to_order 
        method to generate a payment request or a receive order.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a call to method prepare_to_order."""

        if context is None:
            context = {}

        to_order = []
        for cv in self.browse(cr, uid, ids, context=context):
            for cv_line in cv.distribution_line_ids:
                if not cv_line.order_id or \
                                cv_line.order_id.state == 'discarded' or \
                                cv_line.order_id.state == 'rejected':
                    to_order.append(cv_line.id)
        if to_order:
            return self.pool.get('df.distribution.line').prepare_to_order(cr,
                                            uid, to_order, context=context)
        else:
            raise osv.except_osv(_("Error"),
                                 _("No distribution detail line for order."))

df_distribution()


class df_distribution_line(osv.osv):
    """
    This class model amount distribution lines. For each line it is
    generated a payment request or receive order depends the nature of
    the financial document selected in the distribution.
    
    line_date: type date.
    reference: type char, Character string that references the detail
                         line of the bill.
    partner_id: type many2one.
    partner_bank_account_id: type many2one, Bank account associated with the
                                            partner.
    amount: type float.
    indicator_id: type many2one.
    analytic_id: type many2one, Relation with the analytic account.
    counter_value_id: type many2one.
    order_id: type many2one.
    order_ids: type related(one2many).
    request_id: type many2one.
    state: type function(selection).
    company_id: type related(integer).
    contervalue_document_partner_id: type integer.
    company_partner_id: type integer.
    real_nature: type char.
    real_currency: type integer.
    move_ids: type one2many.
    
    unique_line: unique(line_date, partner_id, indicator_id, analytic_id,
                        counter_value_id),
    The relation of the fields date, client/supplier, indicator and analytic
    account most be unique.
            
    _check_amount: The amount of detail lines must be greater than zero.
    """

    _name = 'df.distribution.line'

    def _accounting_distribution(self, cr, uid, ids, order_obj,
                                 revert=False, request=False, context=None):
        """This function _accounting_distribution: Create an accounting move
        line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param order_obj: the order object,
        @param revert:,
        @param request:, 
        @param context: context arguments, like lang, time zone
        @return: Returns None."""

        partner_id = order_obj.partner_id
        partner_bank_account_id = order_obj.partner_bank_account_id
        order_line_id = order_obj.detail_lines_ids[0]
        for line in self.browse(cr, uid, ids, context=context):
            move_obj = False
            distribution_obj = self.pool.get('df.distribution').browse(cr, uid,
                            line.counter_value_id.id, context=context)

            concept_id = order_line_id.concept_id
            if not concept_id:
                raise osv.except_osv(_('Error !'),
                            _("Please, you must define a concept "
                            "for the order detail line."))
            account_id = False
            account2_id = concept_id.property_account_id.id
            credit = 0.0
            debit = 0.0
            credit2 = 0.0
            debit2 = 0.0
            amount_original_currency = 0.0
            if distribution_obj.nature == "debit":
                account_id = partner_id.property_account_various_receivable.id
                if not account_id:
                    raise osv.except_osv(_('Error !'),
                            _("Please, you must define a various"
                            "receivable account for the partner."))
                amount_original_currency += order_obj.amount
                debit += self.pool.get('res.currency').\
                    compute(cr, uid, partner_bank_account_id.currency.id,
                                        order_obj.company_id.currency_id.id,
                                                         order_obj.amount,
                                                            context=context)
                credit2 = debit
            else:
                account_id = partner_id.property_account_various_payable.id
                if not account_id:
                    raise osv.except_osv(_('Error !'),
                            _("Please, you must define a various"
                            "payable account for the partner."))
                amount_original_currency += order_obj.amount
                credit += self.pool.get('res.currency').\
                    compute(cr, uid, partner_bank_account_id.currency.id,
                                        order_obj.company_id.currency_id.id,
                                                         order_obj.amount,
                                                            context=context)
                debit2 = credit
            indicator_id = order_line_id.financial_id.id
            account_analytic_id = order_line_id.account_analytic_id.id
            original_currency = \
                            order_obj.payment_request_type_id.currency_id.id
            if revert:
                temp = credit
                credit = debit
                debit = temp
                temp = credit2
                credit2 = debit2
                debit2 = temp
            move_line1_values = {
                                  'move_id': move_obj,
                                  'name': _("Contervalue account move line ") +
                                                         '1',
                                  'account_id': account_id,
                                  'partner_id': partner_id.id,
                                  'debit': debit,
                                  'credit': credit,
                                  'indicator_id': indicator_id,
                                  'analitic_account_id': account_analytic_id,
                                  'original_currency': original_currency,
                                  'amount_original_currency':
                                                amount_original_currency
                                }
            move_line2_values = {
                                  'move_id': move_obj,
                                  'name': _("Contervalue account move line ") +
                                                         '2',
                                  'account_id': account2_id,
                                  'partner_id': partner_id.id,
                                  'debit': debit2,
                                  'credit': credit2,
                                  'indicator_id': indicator_id,
                                  'analitic_account_id': account_analytic_id,
                                  'original_currency': original_currency,
                                  'amount_original_currency':
                                                amount_original_currency
                                }
            journal_id = distribution_obj.\
                                finance_document_id.company_bank_account_id. \
                                    journal_id.id
            if not journal_id:
                raise osv.except_osv(_('Error !'),
                            _("Please, you must define a journal in the "
                            "company bank account of the financial document"))
            date = distribution_obj.date
            periods = self.pool.get('account.period').find(cr, uid, date,
                                                            context=context)
            period_id = False
            if periods:
                for period in self.pool.get('account.period').browse(cr, uid,
                                                    periods, context=context):
                    if period.date_start != period.date_stop:
                        period_id = period.id
                if not period_id:
                    raise osv.except_osv(_('Error !'),
                            _("There are not a period defined."))
            else:
                raise osv.except_osv(_('Error !'),
                            _("There are not a period defined."))
            narration = _('Distribution document type') + ' ' + \
                    _('with nature') + distribution_obj.nature + ' ' + \
                    _('in the state') + distribution_obj.state + ' ' + \
                    _('and date ') + distribution_obj.date
            name = _('distribution') + '/' + distribution_obj.\
                                finance_document_id.code + '/' + \
                                distribution_obj.date
            ref = ""
            if name:
                ref = name.replace('/', '')
            move_values = {
                                'journal_id': journal_id,
                                'period_id': period_id,
                                'date': date,
                                'narration': narration,
                                'module': "distribution",
                                'name': name,
                                'ref': ref,
                                'state': 'draft',
                                'line_id': [(0, 0, move_line1_values),
                                            (0, 0, move_line2_values)],
                                }
            pool_account_move = self.pool.get('account.move')
            move_obj = pool_account_move.create(cr,
                                        uid, move_values, context=None)
            pool_account_move.button_validate(cr, uid, [move_obj], context)

            pool_distribution_line = self.pool.get('df.distribution.line')
            context['write'] = distribution_obj.\
                                finance_document_id.company_bank_account_id. \
                                    journal_id.type
            pool_distribution_line.write(cr, uid, line.id,
                            {'move_ids': [(4, move_obj)]},
                            context=context)
            context['accounting'] = True

    def _request_state_change(self, cr, uid, ids, context=None):
        """This function _request_state_change: Is execute when a payment
        request's state change. Case the request change to discarded or
        rejected then delete the relation of the request with the distribution
        and the distribution line change to draft. Case the request change to
        draft, open, pending or approved the distribution line change to
        ordered. In other case the distribution line change to paid.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the key of the record that
        changed."""

        if context is None:
            context = {}
        res = {}
        for req in self.browse(cr, uid, ids, context=context):
            pool_req_delg = self.pool.get('df.distribution.request.delegation')
            req_delg_id = pool_req_delg. \
                    search(cr, uid, [('inherit_request_id', '=', req.id)],
                                                             context=context)
            if req_delg_id:
                req_delg = pool_req_delg.browse(cr, uid, req_delg_id[0],
                                                        context=context)
                if req_delg.distribution_line_request_id:
                    if req_delg.state in ['discarded', 'rejected']:
                        pool_req_delg.write(cr, uid, req_delg_id,
                                        {
                                         'distribution_request': False,
                                         'distribution_line_request_id': False
                                         },
                                        context=context)
                    for cv_line in req_delg.distribution_line_request_id.\
                                                        distribution_line_ids:
                        if cv_line.request_id.id == req_delg.id:
                            if req_delg.state in ['discarded', 'rejected']:
                                self.pool.get('df.distribution.line').\
                                    write(cr, uid, cv_line.id,
                                          {'state': 'draft'}, context=context)
                            elif req_delg.state in ['draft', 'open', 'pending',
                                                'approved']:
                                self.pool.get('df.distribution.line').\
                                    write(cr, uid, cv_line.id,
                                      {'state': 'ordered'}, context=context)
                            else:
                                self.pool.get('df.distribution.line').\
                                    write(cr, uid, cv_line.id,
                                          {'state': 'paid'}, context=context)
                            res[cv_line.id] = True
        return res.keys()

    def _set_state(self, cr, uid, ids, field_name, args, context=None):
        """This function _set_state: Setting the state to the distribution
        lines of payment requests and receive orders.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the field name,
        @param args: An optional dictionary,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for line in self.browse(cr, uid, ids, context=context):
            state = 'draft'
            if line.order_id:
                order_state = line.order_id.state
                if order_state == 'draft' or order_state == 'open' or \
                 order_state == 'pending' or order_state == 'approved':
                    state = 'ordered'
                    if order_state == 'approved':
                        if not 'accounting' in context:
                            self._accounting_distribution(cr, uid, ids,
                                        line.order_id, False, context=context)
                elif order_state == 'paid' or order_state == 'received':
                    state = 'paid'
                elif order_state in ['discarded',
                                     'rejected']:
                    self.write(cr, uid, ids, {'order_id': False},
                                                            context=context)
                    state = 'draft'
                    if order_state == 'discarded':
                        self._accounting_distribution(cr, uid, ids,
                                        line.order_id, True, context=context)

            if line.request_id:
                if 'belong' in context:
                    order = self.pool.get('df.payment.order').\
                                browse(cr, uid, context.get('belong_line'),
                                       context=context)
                    del context['belong']
                    del context['belong_line']
                    order_state = order.state
                    if order_state == 'draft' or order_state == 'open' or \
                     order_state == 'pending' or order_state == 'approved':
                        state = 'ordered'
                        if order_state == 'approved':
                            self._accounting_distribution(cr, uid, ids,
                                              order, False, context=context)
                    elif order_state == 'paid' and line.request_id.amount - \
                            line.request_id.payed_amount == 0:
                        state = 'paid'
                    elif order_state == 'paid' and line.request_id.amount - \
                            line.request_id.payed_amount != 0:
                        state = 'ordered'
                    elif order_state == 'received':
                        state = 'paid'
                    elif order_state in ['discarded',
                                         'rejected']:
                        state = 'draft'
                        if order_state == 'discarded':
                            self._accounting_distribution(cr, uid, ids,
                                            order, True, context=context)

                else:
                    request_state = line.request_id.state
                    if request_state == 'draft' or request_state == 'open' or \
                     request_state == 'pending' or request_state == 'approved':
                        state = 'ordered'
                    elif request_state == 'paid':
                        state = 'paid'
                    elif request_state in ['discarded',
                                         'rejected']:
                        self.write(cr, uid, ids, {'request_id': False},
                                                            context=context)
                        state = 'draft'
            res[line.id] = state
        return res

    def _order_state_change(self, cr, uid, ids, context=None):
        """This function _order_state_change: Is execute when a order's state 
        change. Case the order change to discarded or rejected then delete the
        relation of the order with the distribution and the distribution line
        change to draft. Case the order change to draft, open, pending or
        approved the distribution line change to ordered. In other case the
        distribution line change to paid.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the key of the record that
        changed."""

        if context is None:
            context = {}
        res = {}
        for ord_ in self.browse(cr, uid, ids, context=context):
            if ord_.payment_request_id:
                break
            pool_ord_delg = self.pool.get('df.distribution.order.delegation')
            ord_delg_id = pool_ord_delg. \
                    search(cr, uid, [('inherit_order_id', '=', ord_.id)],
                                                             context=context)
            if ord_delg_id:
                ord_delg = pool_ord_delg.browse(cr, uid, ord_delg_id[0],
                                                        context=context)
                if ord_delg.distribution_line_order_id:
                    if ord_delg.state in ['discarded', 'rejected']:
                        pool_ord_delg.write(cr, uid, ord_delg_id,
                                        {
                                         'distribution_order': False,
                                         'distribution_line_order_id': False
                                         },
                                        context=context)
                    for cv_line in ord_delg.distribution_line_order_id.\
                                                        distribution_line_ids:
                        if cv_line.order_id.id == ord_delg.id:
                            if ord_delg.state in ['discarded', 'rejected']:
                                self.pool.get('df.distribution.line').\
                                    write(cr, uid, cv_line.id,
                                          {'state': 'draft'}, context=context)
                            elif ord_delg.state in ['draft', 'open', 'pending',
                                                'approved']:
                                self.pool.get('df.distribution.line').\
                                    write(cr, uid, cv_line.id,
                                      {'state': 'ordered'}, context=context)
                            else:
                                self.pool.get('df.distribution.line').\
                                    write(cr, uid, cv_line.id,
                                          {'state': 'paid'}, context=context)
                            res[cv_line.id] = True
            else:
                distribution_ids = self.pool.get('df.distribution').\
                                        search(cr, uid, [], context=context)
                belong = False
                for distribution in self.pool.get('df.distribution').\
                            browse(cr, uid, distribution_ids, context=context):
                    for cv_line in distribution.distribution_line_ids:
                        if cv_line.request_id:
                            for po in cv_line.request_id.payment_order_ids:
                                if ids[0] == po.id:
                                    belong = True
                                    break
                        if belong:
                            break
                    if belong:
                        break
                if belong:
                    context['belong'] = True
                    context['belong_line'] = ids[0]
                    res[cv_line.id] = True
        return res.keys()

    def _order_line_change(self, cr, uid, ids, context=None):
        """This function _order_line_change: Returns the ids of the related
        orders.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids."""

        if context is None:
            context = {}
        return ids

    def _request_line_change(self, cr, uid, ids, context=None):
        """This function _request_line_change: Return the ids of the related
        requests.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids."""

        if context is None:
            context = {}
        return ids

    def _cv_line_state_change(self, cr, uid, ids, context=None):
        """This function _cv_line_state_change: Return the ids of the
        distribution lines.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids."""

        if context is None:
            context = {}
        return ids

    def _check_amount(self, cr, uid, ids, context=None):
        """This function _check_amount: Check distribution amount is bigger
        than zero.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a True if pass the restrict else False."""

        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.amount > 0:
            return True
        else:
            return False

    def _get_nature(self, cr, uid, context=None):
        """This function _get_nature: Return the nature of the financial
        document related.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns a string with the nature of the related document or
        an empty string."""

        if context == None:
            context = {}
        if 'nature' in context:
            if context.get('nature') == 'credit':
                return 'debit'
            else:
                return 'credit'
        else:
            return ""

    def _get_company_partner(self, cr, uid, context=None):
        """This function _get_company_partner: Return the company's partner
        belong the current distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns a company partner id or False."""

        if context == None:
            context = {}
        if 'company_id' in context:
            return self.pool.get('res.company'). \
                    read(cr, uid, [context.get('company_id')],
                        ['partner_id'], context=context)[0]['partner_id'][0]
        return False

    def _get_document_partner(self, cr, uid, context=None):
        """This function _get_document_partner: Return the company's partner
        belong the financial document related.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns a partner id or False."""

        if context == None:
            context = {}
        if 'finance_document_id' in context:
            return self.pool.get('df.finance.document'). \
                read(cr, uid, [context.get('finance_document_id')],
                     ['partner_id'], context=context)[0]['partner_id'][0]
        return False

    def _get_currency(self, cr, uid, context=None):
        """This function _get_currency: Return the currency belong the
        financial document related.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns a currency id or False."""

        if context == None:
            context = {}
        if 'finance_document_id' in context and 'distribution' in context:
            currency = self.pool.get('df.finance.document'). \
                browse(cr, uid, context.get('finance_document_id')). \
                    currency_id.id
            return currency
        else:
            return False

    _columns = {
                'line_date': fields.date('Date to order', required=True),
                'reference':
                    fields.char('Reference', size=64, required=True,
                    help="Character string that references the detail "
                         "line of the bill."),
                'partner_id':
                    fields.many2one('res.partner', 'Partner', required=True),
                'partner_bank_account_id':
                    fields.many2one('res.partner.bank', 'Partner bank account',
                            help="Bank account associated with the partner.",
                            required=True),
                'amount':
                    fields.float('Amount', required=True),
                'indicator_id':
                    fields.many2one('df.indicator', 'Indicator',
                                                                required=True),
                'analytic_id':
                     fields.many2one('account.analytic.account',
                                               'Analytic account',
                                                help="Relation with the "
                                                " analytic account"),
                'counter_value_id':
                    fields.many2one('df.distribution',
                            'Distribution', ondelete='cascade'),
                'order_id':
                    fields.many2one('df.distribution.order.delegation',
                                            'Associated order line'),
                'order_ids': fields.related('request_id',
                                            'payment_order_ids',
                                            type='one2many',
                                            relation='df.payment.request',
                                            string='Orders'),
                'request_id':
                    fields.many2one('df.distribution.request.delegation',
                                            'Associated solicitude line'),

                'state': fields.function(_set_state,
                                        method=True,
                                        string='State',
                                        type='selection',
                                        selection=[
                                       ('ordered', _('Ordered')),
                                       ('paid', _('Completed')),
                                       ('unsaved', _('Pending')),
                                       ('draft', _('Pending')),
                                        ],
                                        store={
                                                 'df.payment.request':
                                                  (
                                                  _request_state_change,
                                                    ['state'], 10),
                                                 'df.payment.order':
                                                  (
                                                  _order_state_change,
                                                  ['state'], 10),
                                                 'df.distribution.line':
                                                  (_order_line_change,
                                                  ['order_id', 'order_ids',
                                                   'request_id'], 10)
                                               },
                                        readonly=True),
                'company_id': fields.related('counter_value_id',
                                                'company_id',
                                                type='integer',
                                                string="Company"),
                'contervalue_document_partner_id': fields.integer(''),
                'company_partner_id': fields.integer(''),
                'real_nature': fields.char('', size=32),
                'real_currency': fields.integer(''),
                'move_ids':
                    fields.one2many('account.move', 'conuntervalue_line_id',
                                                            'Account Move'),

    }
    _defaults = {
        'analytic_id': False,
        'real_nature': _get_nature,
        'real_currency': _get_currency,
        'company_partner_id': _get_company_partner,
        'contervalue_document_partner_id': _get_document_partner
    }
    _sql_constraints = [
                        ('unique_line',
                        'unique(line_date, '
                            'partner_id, '
                            'indicator_id, '
                            'analytic_id, '
                            'counter_value_id)',
                        _('The relation of the fields date, client/supplier, '
                          'indicator and analytic account most be unique.')),
                        ]
    _constraints = [(_check_amount,
                    _('The amount of detail lines must be greater than zero.'),
                    ['amount']),
                    ]

    def prepare_to_order(self, cr, uid, ids, context=None):
        """This function prepare_to_order: Generate a payment request or a
        receive order from the distribution detail line depending of the nature
        of the selected financial document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids."""

        if context is None:
            context = {}

        order_lines = []
        for this_line in self.browse(cr, uid, ids, context):
            if not this_line.order_id.id or \
                    this_line.order_id.order_id.state in ['discarded',
                                                                'rejected']:
                distribution = this_line.counter_value_id
                order_is_debit = False \
                        if distribution.finance_document_id.nature == 'debit' \
                                        else True
                nature = 'debit' if order_is_debit else 'credit'
                currency = distribution.company_bank_account_id.currency.id
                req_type = self.pool.get('df.payment.request.type'). \
                            search(cr, uid, [('nature', '=', nature),
                                ('currency_id', '=', currency)], limit=1)
                if not req_type:
                    raise osv.except_osv(_('Error !'),
                            _("Please, you must define a request"
                            " type that correspond with the nature and"
                        " currency of the document's company bank account."))
                if 'nature' in context:
                    context['nature'] = nature
                account_id = this_line.partner_bank_account_id.id
                company_id = this_line.company_id
                amount = self.pool.get('res.currency').compute(cr, uid,
                                distribution.finance_document_id.\
                                        company_bank_account_id.currency.id,
                                distribution.company_id.currency_id.id,
                                this_line.amount)
                line_values = {
                        'reference': this_line.reference,
                        'nature': nature,
                        'is_debit': order_is_debit,
                        'financial_id': this_line.indicator_id.id,
                        'account_analytic_id': this_line.analytic_id.id,
                        'amount': amount,
                        }

                order_values = {
                         'payment_request_type_id': req_type[0],
                         'emission_date': this_line.line_date,
                         'reception_date': this_line.line_date,
                         'partner_id': this_line.partner_id.id,
                         'bank_account_id': \
                                    distribution.company_bank_account_id.id,
                         'partner_bank_account_id': account_id,
                         'is_debit': order_is_debit,
                         'provenance': "distribution",
                         'detail_lines_ids': [(0, 0, line_values)],
                         'company_id': this_line.company_id
                        }

                if order_is_debit:
                    order_values['distribution_line_request_id'] = \
                                                            distribution.id
                    order_values['distribution_order'] = True

                    pool_payment_request_delegation = \
                            self.pool.get('df.distribution.request.delegation')
                    the_request_delegation = \
                                pool_payment_request_delegation.create(cr,
                                            uid, order_values, context=None)
                    order_lines.append(the_request_delegation)
                    this_line.write({'request_id': the_request_delegation,
                             'state': 'ordered'}, context=context)
                    self.pool.get('df.distribution').write(cr, uid,
                                distribution.id,
                                {'amount_to_be_cv': context['amount_to_be_cv'],
                                 'request_ids': [(4, the_request_delegation)]},
                                context)

                else:
                    order_values['distribution_line_order_id'] = \
                                                                distribution.id
                    order_values['distribution_request'] = True
                    order_values['partner_company_id'] = \
                            self.pool.get('res.company').browse(cr, uid,
                                                    company_id).partner_id.id

                    pool_payment_order_delegation = \
                            self.pool.get('df.distribution.order.delegation')
                    the_order_delegation = \
                            pool_payment_order_delegation.create(cr, uid,
                                                 order_values, context=context)
                    order_lines.append(the_order_delegation)
                    this_line.write({'order_id': the_order_delegation,
                             'state': 'ordered'}, context=context)
                    self.pool.get('df.distribution').write(cr, uid,
                                distribution.id,
                                {'amount_to_be_cv': context['amount_to_be_cv'],
                                 'order_ids': [(4, the_order_delegation)]},
                                context)

        return order_lines

    def create(self, cr, uid, values, context=None):
        """This function create: Set to draft the distribution detail line
        with it is create.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param values: A dictionary with the values of the new record,
        @param context: context arguments, like lang, time zone
        @return: Returns the id of the new record created."""

        if context is None:
            context = {}
        values.update({'state': 'draft'})
        return super(df_distribution_line, self).create(cr, uid, values,
                                                            context=context)

    def write(self, cr, uid, ids, values, context=None):
        """This function write: Call parent write method.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param values: A dictionary with the values was changed,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the values was changed."""

        if context is None:
            context = {}
        return super(df_distribution_line, self).write(cr, uid,
                                                        ids, values, context)

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: The distribution line can not be deleted in
        ordered or paid state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @return: Returns a list with the records will unlink."""

        if context is None:
            context = {}
        for line in self.browse(cr, uid, ids, context=context):
            if line.state in ['ordered', 'paid']:
                raise osv.except_osv(_("Error"),
                                _("You cannot delete ordered or paid"
                                " distribution detail lines."))
        return super(df_distribution_line, self).\
                                        unlink(cr, uid, ids, context=context)

    def default_get(self, cr, uid, fields, context=None):
        """This function  default_get: For default set unsaved state to a
        distribution line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param fields: the list of fields,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the defaults values."""

        if context is None:
            context = {}
        defaults = super(df_distribution_line, self).default_get(cr,
                                            uid, fields, context=context)
        defaults['state'] = "unsaved"
        return defaults

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """This function  fields_view_get: Call parent fields_view_get
        method.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param view_id: the id of the view loaded,
        @param view_type: the type of the view loaded, 
        @param context: context arguments, like lang, time zone,
        @param toolbar: contains a list of reports, wizards, and links related
        to current model,
        @param submenu: Deprecated,
        @return: Returns architecture of the view."""

        if context is None:
            context = {}
        res = super(df_distribution_line, self).fields_view_get(cr, uid,
                                                            view_id, view_type,
                                                            context=context,
                                                            toolbar=toolbar,
                                                            submenu=submenu)
        return res

    def dateline_onchange(self, cr, uid, ids, date, line_date, context=None):
        """This function  dateline_onchange: Check the line date is not greater
        than the distribution date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param date: the date distribution was created,
        @param line_date: the date distribution's line was created,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the values fields,
        the domains of the affected fields and the warnings."""

        if context is None:
            context = {}
        value = {}
        warning = {}
        if date and line_date:
            distribution_date = datetime.strptime(date, '%Y-%m-%d')
            line_date = datetime.strptime(line_date, '%Y-%m-%d')
            if line_date < distribution_date:
                warning['title'] = _('Error')
                warning['message'] = _('The date of the this line'
                                ' cannot be before to the distribution date')
                value['line_date'] = ''
        return {'value': value,
                'domain': {},
                'warning': warning}

df_distribution_line()


class df_distribution_order(osv.osv):
    """This class extend df.payment.order model to add some functionalities."""

    _name = "df.payment.order"
    _inherit = 'df.payment.order'
    _description = 'Distribution Order Extended'

    def __init__(self, pool, cr):
        """This function __init__: Add value distribution to the provenance
        attribute.
        @param self: the self object of class Python,
        @param pool: the pool object,
        @param cr: the current row, from the database cursor,
        @return: Returns None."""

        t = tuple(['distribution', _('Distribution')])
        if t not in  self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(t)
        super(df_distribution_order, self).__init__(pool, cr)

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Check the orders provenance form distribution
        can not be deleted.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids to be unlinked."""

        payroll_payment_order_ids = self.search(cr, uid,
                                        [('id', 'in', ids),
                                         ('provenance', '=', 'distribution')],
                                                context=context, count=True)
        if payroll_payment_order_ids:
            raise osv.except_osv(_('Error'),
                                 _("You can not delete a payment order with "
                                   "provenance from distribution."))
        return super(df_distribution_order, self).unlink(cr, uid, ids,
                                                         context=context)

df_distribution_order()


class df_distribution_order_delegation(osv.osv):
    """
    This class delegate from df.payment.order model and add some
    attributes.
    
    inherit_order_id: type many2one.
    distribution_line_order_id: type many2one, Distribution associated
                                                 with the payment order.
    distribution_order: type boolean.
    """

    _name = 'df.distribution.order.delegation'
    _inherits = {'df.payment.order': "inherit_order_id"}

    _rec_name = 'payment_order_number'

    _defaults = {
        'provenance': 'distribution',
        'distribution_order': False
        }

    _columns = {
        'inherit_order_id': fields.many2one('df.payment.order',
                                            ondelete='cascade',
                                            required=True),
        'distribution_line_order_id': fields.many2one('df.distribution',
                                           help='Distribution associated ' \
                                             ' with the payment order.',
                                             string='Distribution Line'),
        'distribution_order': fields.boolean('Distribution',
                                readonly=True)
        }

df_distribution_order_delegation()


class df_distribution_request(osv.osv):
    """This class extend df.payment.request model to add some
    functionalities."""

    _name = "df.payment.request"
    _inherit = 'df.payment.request'
    _description = 'Distribution Request Extended'

    def __init__(self, pool, cr):
        """This function __init__: Add value distribution to the provenance
        attribute.
        @param self: the self object of class Python,
        @param pool: the pool object,
        @param cr: the current row, from the database cursor,
        @return: Returns None."""

        t = tuple(['distribution', _('Distribution')])
        if t not in  self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(t)
        super(df_distribution_request, self).__init__(pool, cr)

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Check the requests provenance form
        distribution can not be deleted.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids to be unlinked."""

        payroll_payment_order_ids = self.search(cr, uid,
                                        [('id', 'in', ids),
                                         ('provenance', '=', 'distribution')],
                                                context=context, count=True)
        if payroll_payment_order_ids:
            raise osv.except_osv(_('Error'),
                             _("You can not delete a payment "
                               "request with provenance from distribution."))
        return super(df_distribution_request, self).unlink(cr, uid, ids,
                                                           context=context)

df_distribution_request()


class df_distribution_request_delegation(osv.osv):
    """
    This class delegate from df.payment.request model and add some
    attributes.
    
    inherit_request_id: type many2one.
    distribution_line_request_id: type many2one, Distribution associated
                                                 with the request order.
    distribution_request: type boolean.
    """

    _name = 'df.distribution.request.delegation'
    _inherits = {'df.payment.request': "inherit_request_id"}

    _rec_name = 'payment_request_number'

    _defaults = {
        'provenance': 'distribution',
        'distribution_request': False
        }

    _columns = {
        'inherit_request_id': fields.many2one('df.payment.request',
                                            ondelete='cascade',
                                            required=True),
        'distribution_line_request_id': fields.many2one('df.distribution',
                                           help='Distribution associated ' \
                                             ' with the request order.',
                                             string='Distribution Line'),
        'distribution_request': fields.boolean('Distribution',
                                readonly=True)
        }

df_distribution_request_delegation()


class df_distribution_order_line(osv.osv):
    """
    This class extend from df.payment.order.line to add some
    functionalities.
    
    provenance: type related(string).
    concept_id: type many2one, It is used for accounting for this document.
    """

    _name = "df.payment.order.line"
    _inherit = 'df.payment.order.line'
    _description = 'Distribution Order line Extended'

    _columns = {
                'provenance': fields.related('payment_order_id',
                                                'provenance',
                                                type='string',
                                                string="Provenance"),
                'concept_id':
                    fields.many2one('df.concept', 'Operation',
                        domain="[('property_account_id', '!=', 'False')]",
                        help="It is used for accounting for this document"),
    }

    def show_update_detail_line_wizard(self, cr, uid, ids, context=None):
        """This function show_update_detail_line_wizard: Re collected the order
        detail line's data and call to open_update_payment_order_line2 method
        that replace the call to the original method
        open_update_payment_order_line and show the wizard allow update order
        detail lines.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a view."""

        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        wiz = self.pool.get('df.update.payment.order.line'). \
                        browse(cr, uid, ids[0])
        obj = self.browse(cr, uid, ids[0], context)
        payment_order_id = obj.payment_order_id.id
        reference = obj.reference
        financial_id = obj.financial_id.id
        account_analytic_id = obj.account_analytic_id.id
        concept_id = obj.concept_id.id
        provenance = obj.provenance
        amount = obj.amount
        state = obj.state
        detail_line_id = obj.id
        is_debit = obj.pool.get('df.payment.order').read(cr, uid,
                                        payment_order_id, ['is_debit'])
        wiz_view = wiz.open_update_payment_order_line2(payment_order_id,
                            detail_line_id, reference, financial_id,
                                account_analytic_id, amount, state, is_debit,
                                concept_id, provenance,
                                context=context)
        return wiz_view

df_distribution_order_line()


class df_distribution_update_order_line(osv.osv):
    """
    Extend the model df.update.payment.order.line to add some
    functionalities.
    
    concept_id: type many2one, It is used for accounting for this document
    provenance: type char.
    """

    _name = "df.update.payment.order.line"
    _inherit = 'df.update.payment.order.line'
    _description = 'Update Distribution Order line Extended'

    _columns = {
                'concept_id':
                    fields.many2one('df.concept', 'Operation',
                        domain="[('property_account_id', '!=', 'False')]",
                        help="It is used for accounting for this document"),
                'provenance': fields.char("Provenance", size=32)
    }

    _defaults = {
                 'concept_id': lambda self, cr, uid,
                                     context: context.get('concept_id'),
                 'provenance': lambda self, cr, uid,
                                        context: context.get('provenance'),
        }

    def open_update_payment_order_line2(self, cr, uid, ids, payment_order_id,
                            detail_line_id, reference, financial_id,
                                account_analytic_id, amount, state, is_debit,
                                concept_id, provenance,
                                        context=None):
        """This function open_update_payment_order_line2: Show the wizard with
        the information of the detail line updating.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param payment_order_id: the order id,
        @param detail_line_id: the detail line id,
        @param reference: the reference of the distribution line,
        @param financial_id: the financial indicator of the distribution line,
        @param account_analytic_id: the analytic account of the distribution
        line,
        @param amount: the amount of the distribution line,
        @param state: the state of the distribution line,
        @param is_debit: True if the nature of the financial document related
        is debit,
        @param concept_id: the concept of the order line related,
        @param provenance: the provenance of the order,
        @param context: context arguments, like lang, time zone
        @return: Returns a view."""

        self._AMOUNT = self.pool.get('df.payment.order.line'). \
                browse(cr, uid, detail_line_id, context=context). \
                solicited_amount
        if context is None:
            context = {}
        data_obj = self.pool.get('ir.model.data')
        detail_line = self.pool.get('df.payment.order.line').browse(cr, uid,
                                             detail_line_id, context=context)
        id2 = data_obj._get_id(cr, uid, 'df_payment_order',
                                'df_update_payment_order_line_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id

        title = _("Update detail line")
        hide_btn_received = True
        hide_btn_paid = True
        if is_debit['is_debit'] and state == 'approved':
            title = _("Update payment order detail line")
            hide_btn_paid = False
        if not is_debit['is_debit'] and state == 'approved':
            title = _("Update recovery order detail line")
            hide_btn_received = False

        value = {
                'name': title,
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.update.payment.order.line',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'payment_order_id': payment_order_id,
                            'detail_line_id': detail_line_id,
                            'reference': reference,
                            'nature': detail_line.nature,
                            'financial_id': financial_id,
                            'account_analytic_id': account_analytic_id,
                            'concept_id': concept_id,
                            'provenance': provenance,
                            'amount': amount,
                            'state': state,
                            'hide_btn_paid': hide_btn_paid,
                            'hide_btn_received': hide_btn_received,
                            'is_debit': is_debit['is_debit'],
                            }
                 }
        return value

    def update_payment_order_line2(self, cr, uid, ids, context=None):
        """This function update_payment_order_line2: Update the amount and
        concept of the detail line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns close action."""

        obj_detail_line = self.pool.get('df.payment.order.line'). \
             browse(cr, uid, context.get('detail_line_id'), context)
        amount = self.browse(cr, uid, ids[0], context).amount
        concept_id = self.browse(cr, uid, ids[0], context).concept_id.id
        obj_detail_line.write({'amount': amount, 'solicited_amount': amount,
                               'concept_id': concept_id})
        return {'type': 'ir.actions.act_window_close'}

df_distribution_update_order_line()


class df_account_move_ext(osv.osv):
    """
    Extend the model account.move to add an attribute.

    conuntervalue_line_id: type many2one.
    """

    _name = 'account.move'
    _inherit = 'account.move'
    _description = 'Distribution Extended'

    _columns = {
        'conuntervalue_line_id':
            fields.many2one('df.distribution.line',
                            'Distribution line', readonly=True)
                }
df_account_move_ext()


class df_distribution_ext(osv.osv):
    """
    Extend the model df.distribution to add some attributes.
    
    order_ids: type one2many.
    request_ids: type one2many.
    """

    _name = "df.distribution"
    _inherit = 'df.distribution'
    _description = 'Distribution Extended'

    _columns = {
        'order_ids':
                    fields.one2many('df.distribution.order.delegation',
                                     'distribution_line_order_id',
                                                'Order'),
        'request_ids':
                    fields.one2many('df.distribution.request.delegation',
                                    'distribution_line_request_id',
                                                'Request'),
    }
df_distribution_ext()


class res_partner(osv.osv):
    """Extend the model res.partner to add some functionalities."""

    _name = 'res.partner'
    _inherit = 'res.partner'

    def name_search(self, cr, user, name, args=None, operator='ilike',
                    context=None, limit=80):
        """This function name_search: Returns the correct partners depends the
        nature of the financial document selected.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current users ID for security checks,
        @param name: name to search
        @param args: other args,
        @param operator: default operator is 'ilike', it can be changed
        @param context: context arguments, like lang, time zone,
        @param limit: Returns first 'n' ids of complete result, default is 80,
        @return: Returns list of tuples compose with the name and the id."""

        if context is None:
            context = {}
        if context.get('partner_data', False):
            finance_document_id = context.get('finance_document_id', False)
            doc_obj = self.pool.get('df.finance.document').browse(cr, user,
                                                          finance_document_id,
                                                          context=context)
            if doc_obj.nature == 'credit':
                ids = self.search(cr, user,
                                    [('supplier', '=', True)],
                                    context=context)
            elif doc_obj.nature == 'debit':
                ids = self.search(cr, user,
                                        [('customer', '=', True)],
                                        context=context)
            res_partners = self.browse(cr, user, ids, context=context)
            response = []
            for par in res_partners:
                response.append((par.id, par.name))
            return response
        else:
            return super(res_partner, self).name_search(cr, user,
                    name, args, operator, context, limit)

    def search(self, cr, user, args, offset=0, limit=None, order=None,
               context=None, count=False):
        """This function search: Return the ids list depend the nature of the
        financial document selected in the distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current users ID for security checks,
        @param args: An optinal dictionary for other args,
        @param offset: optional number of records to skip,
        @param limit: Cant of results returned,
        @param order: Specified the orde ASC or DESC,
        @param context: context arguments, like lang, time zone,
        @param count: if True, returns only the number of records matching the
        criteria, not their ids,
        @return: Returns a list of ids."""

        if context is None:
            context = {}
        if context.get('partner_data', False):
            finance_document_id = context.get('finance_document_id', False)
            doc_obj = self.pool.get('df.finance.document').browse(cr, user,
                                                          finance_document_id,
                                                          context=context)
            if doc_obj.nature == 'credit':
                return super(res_partner, self).search(cr, user,
                                             [('supplier', '=', True)],
                                        offset, limit, order, context, count)
            elif doc_obj.nature == 'debit':
                return super(res_partner, self).search(cr, user,
                                                [('customer', '=', True)],
                offset, limit, order, context, count)
        else:
            return super(res_partner, self).search(cr, user, args,
                offset, limit, order, context, count)

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Check can not delete a partner related with a
        distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a call to unlink method."""

        if context is None:
            context = {}
        acc_counter = False
        pool_counter = self.pool.get('df.distribution.line')
        counter_ids = pool_counter.search(cr, uid, [])
        counter_obj = pool_counter.browse(cr, uid, counter_ids,
                                            context=context)
        my_partner = self.browse(cr, uid, ids[0], context=context)
        for aux in counter_obj:
            if aux.partner_id.id == my_partner.id:
                acc_counter = True
                break
        if acc_counter:
            raise osv.except_osv(_("Warning"),
                            _("You can not delete this partner because it "
                        "is associated with a distributions instrument."))
        else:
            return super(res_partner, self).\
                                        unlink(cr, uid, ids, context=context)
res_partner()


class df_finace_document(osv.osv):
    """
    Extend the financial document to add some functionalities.
    
    cv_state: type function(selection).
    amount_to_cv: type function(float).
    percent: type function(float).
    is_distribution: type function(selection)
    """

    _name = "df.finance.document"
    _inherit = 'df.finance.document'

    def _amount_to_cv(self, cr, uid,  ids, field_name, args, context=None):
        """This function _amount_to_cv: Calculate the amount is not distributed
        yet for each document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for doc in self.browse(cr, uid, ids, context=context):
            cv_model = self.pool.get('df.distribution')
            cv_ids = cv_model.search(cr, uid,
                    [('finance_document_id', '=', doc.id)], context=context)
            doc_cv_amount = 0.00
            for cv in cv_model.browse(cr, uid, cv_ids, context=context):
                cv_amount = 0.00
                for line in cv.distribution_line_ids:
                    cv_amount = cv_amount + line.amount
                doc_cv_amount = doc_cv_amount + cv_amount
            res[doc.id] = doc.amount - doc_cv_amount
        return res

    def _document_state_change(self, cr, uid, ids, context=None):
        """This function _document_state_change: Return the ids of the document
        that change its states.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids."""

        if context is None:
            context = {}
        return ids

    def _order_state_change(self, cr, uid, ids, context=None):
        """This function _order_state_change: Is execute when an order state
        change. Return the orders that change.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for order in self.browse(cr, uid, ids, context=context):
            if order.distribution_line_order_id:
                res[order.distribution_line_order_id.\
                                finance_document_id.id] = True
        return res.keys()

    def _cv_state_change(self, cr, uid, ids, context=None):
        """This function _cv_state_change: Is execute when a distribution state
        change. Return the distributions that change.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return:  Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for cv in self.browse(cr, uid, ids, context=context):
            res[cv.finance_document_id.id] = True
        return res.keys()

    def _cv_state(self, cr, uid,  ids, field_name, args, context=None):
        """This function _cv_state: Set the document's distribution state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the name of the field,
        @param args: An optinal dictionary for other args,
        @param context: context arguments, like lang, time zone
        @return:  Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if not context.get('cv_closed', False) and \
                                        doc.cv_state not in ['cv_closed']:

                cv_model = self.pool.get('df.distribution')
                cv_ids = cv_model.search(cr, uid,
                    [('finance_document_id', '=', doc.id)], context=context)
                if cv_ids:
                    state = False
                    for cv in cv_model.browse(cr, uid, cv_ids,
                                                            context=context):
                        if cv.state != 'closed':
                            state = 'open'
                            break
                    if not state:
                        if doc.amount_to_cv == 0.00:
                            state = 'cv_closed'
                        else:
                            state = 'available'
                    res[doc.id] = state
                else:
                    res[doc.id] = False
            else:
                res[doc.id] = 'cv_closed'
        return res

    def _percent(self, cr, uid,  ids, field_name, args, context=None):
        """This function _percent: Calculate the percent document's
        distribution completed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the name of the field,
        @param args: An optinal dictionary for other args,
        @param context: context arguments, like lang, time zone
        @return:  Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.amount - doc.amount_to_cv > 0:
                res[doc.id] = \
                            (doc.amount - doc.amount_to_cv) * 100 / doc.amount
            else:
                res[doc.id] = 0.00
        return res

    def _is_distribution(self, cr, uid,  ids, field_name, args, context=None):
        """This function _is_distribution: Always return distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param field_name: the name of the field,
        @param args: An optinal dictionary for other args,
        @param context: context arguments, like lang, time zone
        @return:  Returns a dictionary with the keys that change."""

        if context is None:
            context = {}
        res = {}
        for doc in self.browse(cr, uid, ids, context=context):
            cv_model = self.pool.get('df.distribution')
            cv_ids = cv_model.search(cr, uid,
                    [('finance_document_id', '=', doc.id)], context=context)
            text = ''
            if cv_ids:
                text = 'distribution' if \
                    cv_model.browse(cr, uid, cv_ids, context=context)[0].\
                                    distribution else 'distribution'
            res[doc.id] = text
        return res

    def close_document(self, cr, uid, ids, context=None):
        """This function close_document: Close the document's distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a call to a write method."""

        if context is None:
            context = {}
        context.update({'cv_closed': True})
        return self.write(cr, uid, ids, {'cv_state': 'cv_closed'},
                                                            context=context)

    _columns = {
                'cv_state': fields.function(_cv_state,
                                    method=True,
                                    string='Distribution state.',
                                    type='selection',
                                    selection=[
                                           ('open', _('Open')),
                                           ('available',
                                                _('Available')),
                                           ('cv_closed',
                                                _('Closed document')),
                                    ],
                                    store={
                                           'df.distribution.order.delegation':
                                               (_order_state_change,
                                                ['state'], 20),
                                           'df.distribution':
                                               (_cv_state_change,
                                                ['state'], 20),
                                           'df.finance.document':
                                               (_document_state_change,
                                                ['cv_state'], 40)
                                              },
                                    readonly=True),

                'amount_to_cv': fields.function(_amount_to_cv,
                                    method=True,
                                    string='Amount to distribute',
                                    type='float',
                                    store=False),
                'percent': fields.function(_percent,
                                            method=True,
                                            string='Percent',
                                            type='float',
                                            store=False,
                                            readonly=True),
                'is_distribution': fields.function(_is_distribution,
                                        method=True,
                                        string='Distribution',
                                        type='selection',
                                        selection=[
                                           ('distribution', _('Distribution'))
                                        ],
                                        store=False,
                                        ),
                }

    def name_get(self, cr, uid, ids, context=None):
        """This function name_get: Return all documents available to be
        distributed in the follow format: document acronym - document code - 
        state date - partner.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a build it name for the record."""

        if context is None:
            context = {}
        if 'distribution' in context:
            var = []
            if ids:
                for doc in self.browse(cr, uid, ids, context):
                    state_date = None
                    processed = False
                    for state in doc.state_historic_ids:
                        if state.state_key == 'processed':
                            date = datetime.strptime(state.state_date,
                                                                    '%Y-%m-%d')
                            state_date = datetime.strftime(date, '%d/%m/%Y')
                            processed = True
                            break
                    var.append((doc.id, doc.acronym + " - " + \
                            doc.code + " - " + \
                            (state_date if processed else '') + " - " + \
                            self.pool.get('res.partner').name_get(cr,
                            uid, [doc.partner_id.id], context=context)[0][1]))
            return var
        else:
            return super(df_finace_document, self).name_get(cr, uid, ids,
                                                            context=context)


df_finace_document()


class df_indicator(osv.osv):
    """
    Extend the model df.indicator to add some functionalities.
    
    distribution:  type boolean.
    """

    _name = "df.indicator"
    _inherit = 'df.indicator'

    _columns = {
                'distribution': fields.boolean('Distribution'),
    }
    _defaults = {
                 'distribution': False,
    }

    def name_search(self, cr, user, name, args=None, operator='ilike',
                                                    context=None, limit=80):
        """This function name_search: Return normal indicators depends the
        nature of the selected financial document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current users ID for security checks,
        @param name: name to search
        @param args: other args,
        @param operator: default operator is 'ilike', it can be changed
        @param context: context arguments, like lang, time zone,
        @param limit: Returns first 'n' ids of complete result, default is 80,
        @return: Returns list of tuples compose with the name and the id."""

        if context is None:
            context = {}
        if context.get('indicator_data', False):
            ids = []
            finance_document_id = context.get('finance_document_id', False)
            doc_obj = self.pool.get('df.finance.document').browse(cr, user,
                                                          finance_document_id,
                                                          context=context)
            if doc_obj.type_id.type in DOCUMENT_GROUP['treasury']:
                args = [('type', '=', 'normal')]
                if doc_obj.nature == 'credit':
                    args.extend([('outcome', '=', True)])
                elif doc_obj.nature == 'debit':
                    args.extend([('income', '=', True)])
                if context.get('distribution', False):
                    args.extend([('distribution', '!=', True)])
                else:
                    args.extend([('distribution', '=', True)])
                ids = self.search(cr, user, args, context=context)
                indicators = self.browse(cr, user, ids, context=context)
                response = [(ind.id, ind.name) for ind in indicators]
                return response
        else:
            return super(df_indicator, self).name_search(cr, user,
                    name, args, operator, context, limit)

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Check can not deleted an indicator related
        with a distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @return: Returns a list with the records will unlink."""

        if context is None:
            context = {}
        acc_counter = False
        pool_counter_line = self.pool.get('df.distribution.line')
        counter_line_ids = pool_counter_line.search(cr, uid, [])
        counter_line_obj = pool_counter_line.browse(cr, uid,
                                                      counter_line_ids,
                                                      context=context)
        my_indicator = self.browse(cr, uid, ids[0], context=context)
        for aux in counter_line_obj:
            if aux.indicator_id.id == my_indicator.id:
                acc_counter = True
                break
        if acc_counter:
            raise osv.except_osv(_("Warning"),
                            _("You can not delete this indicator because "
                            "it is associated with a distribution instrument"))
        else:
            return super(df_indicator, self).\
                                        unlink(cr, uid, ids, context=context)

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """This function fields_view_get: Configure the form view and set read
        only some fields, and set a domain clause depending the nature of the
        financial document selected.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param view_id: the id of the view loaded,
        @param view_type: the type of the view loaded, 
        @param context: context arguments, like lang, time zone,
        @param toolbar: contains a list of reports, wizards, and links related
        to current model,
        @param submenu: Deprecated,
        @return: Returns architecture of the view."""

        if context is None:
            context = {}
        res = super(df_indicator, self).fields_view_get(cr, uid,
                                                            view_id, view_type,
                                                            context=context,
                                                            toolbar=toolbar,
                                                            submenu=submenu)
        if context.get('counter', False):
            if view_type == 'form':
                doc = etree.XML(res['arch'])
                nodes_distribution = doc.xpath(
                                        "///field[@name='distribution']")
                for node in nodes_distribution:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                        in_tree_view=False)
                nodes_cash = doc.xpath("///field[@name='cash']")
                for node in nodes_cash:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_bank = doc.xpath("///field[@name='bank']")
                for node in nodes_bank:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_treasury = doc.xpath("///field[@name='treasury']")
                for node in nodes_treasury:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_income = doc.xpath("///field[@name='income']")
                for node in nodes_income:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_outcome = doc.xpath("///field[@name='outcome']")
                for node in nodes_outcome:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_active = doc.xpath("///field[@name='active']")
                for node in nodes_active:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_parent = doc.xpath("///field[@name='parent_id']")
                for node in nodes_parent:
                        node.set('domain', "")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                nodes_type = doc.xpath("///field[@name='type']")
                for node in nodes_type:
                        node.set('readonly', "True")
                        orm.setup_modifiers(node, None, context=context,
                                                            in_tree_view=False)
                res['arch'] = etree.tostring(doc)

                #Defining the parent_id field domain for indicator
                doc_id = context.get('finance_document_id', False)
                if doc_id:
                    doc = self.pool.get('df.finance.document').browse(cr,
                                                uid, doc_id, context=context)
                    nature = 'income' if doc.nature == 'debit' else 'outcome'
                domain = [('type', '=', 'view'), (nature, '=', 'True')]
                res['fields']['parent_id']['domain'] = domain

        return res

    def default_get(self, cr, uid, fields, context=None):
        """This function default_get: Set defaults values to the attributes.
        Case income and outcome attributes, they are set depending the nature
        of the financial document selected.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param fields: the name of the fields,
        @param context: context arguments, like lang, time zone
        @return: Returns a view."""

        if context is None:
            context = {}
        defaults = super(df_indicator, self).default_get(cr,
                                            uid, fields, context=context)
        if context.get('counter', False):
            defaults['cash'] = False
            defaults['bank'] = False
            defaults['treasury'] = True
            defaults['distribution'] = not context.get('distribution', True)
            defaults['active'] = True
            defaults['type'] = 'normal'
            doc_id = context.get('finance_document_id', False)
            if doc_id:
                doc = self.pool.get('df.finance.document').browse(cr,
                                                uid, doc_id, context=context)
                defaults['income'] = True if doc.nature == 'debit' else False
                defaults['outcome'] = not defaults['income']
        return defaults

    def create(self, cr, uid, values, context=None):
        """This function create: When we go to create an indicator set the
        defaults values.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns the id of the new record created."""

        if context is None:
            context = {}
        if context.get('counter', False):
            defaults = {}
            defaults['cash'] = False
            defaults['bank'] = False
            defaults['treasury'] = True
            defaults['distribution'] = not context.get('distribution', True)
            defaults['active'] = True
            defaults['type'] = 'normal'
            doc_id = context.get('finance_document_id', False)
            if doc_id:
                doc = self.pool.get('df.finance.document').browse(cr,
                                                uid, doc_id, context=context)
#               Version 2.0 Indicadores
#                defaults['nature'] = \
#                            'income' if doc.nature == 'debit' else 'outcome'
                defaults['income'] = True if doc.nature == 'debit' else False
                defaults['outcome'] = not defaults['income']

            values.update(defaults)

        return super(df_indicator, self).create(cr, uid, values, context)

df_indicator()


class df_account_analytic_account_inherit(osv.osv):
    """Extend the model account.analytic.account to add a functionalities."""

    _name = 'account.analytic.account'
    _inherit = 'account.analytic.account'

    def unlink(self, cr, uid, ids, context=None):
        """This function unlink: Check can not delete an analytic account
        related with a distribution.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current users ID for security checks,
        @param ids: the list of ids,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of ids to be unlinked."""

        if context is None:
            context = {}
        acc_doc = False
        pool_counter_line = self.pool.get('df.distribution.line')
        counter_line_ids = pool_counter_line.search(cr, uid, [])
        counter_line_obj = pool_counter_line.browse(cr, uid,
                                                      counter_line_ids,
                                                      context=context)
        my_analytic_account = self.browse(cr, uid, ids[0], context=context)
        for aux in counter_line_obj:
            if aux.analytic_id.id == my_analytic_account.id:
                acc_doc = True
                break
        if acc_doc:
            raise osv.except_osv(_("Warning"),
                    _("You can not delete this analytic account "
        "because is associated with a distribution instrument."))
        else:
            return super(df_account_analytic_account_inherit, self).\
                                        unlink(cr, uid, ids, context=context)

df_account_analytic_account_inherit()
