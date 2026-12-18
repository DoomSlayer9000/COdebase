# -*- coding: utf-8 -*-
"""
Created on August, 2013
@author: ann
"""

import time
from osv import osv
from report import report_sxw
from tools.translate import _
from ..wizard import df_finance_report_wizard
#from ..wizard.df_finance_report_wizard import STATES_DOC_REPORT
from df_finance_report_commons import df_finance_report_commons


class df_finance_multi_query(df_finance_report_commons, report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(df_finance_multi_query, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_finance_documents': self._get_finance_documents,
            'address_company': self.get_address_company,
            'wrap': self.wrap_word_with_out_spaces,
            'get_employee_position': self.get_employee_position,
            'STATUS': self.STATUS,
        })
        self.context = context.copy()

    def _get_finance_documents(self, form):
        doc_reports_by_account = {}
        dict_credit_debit = {'credit': 0.0, 'debit': 0.0}
        general_total = dict_credit_debit.copy()
        join_DOC_FINANCE_CATEG = False
        join_DOC_FINANCE_TYPE = False

        # Getting and setting values from wizard
        currency_id = form['currency_id'][0]
        currency_name = form['currency_id'][1]
        form['currency_id'] = currency_id
        form['type_id'] = form['type_id'] and form['type_id'][0]
        form['indicator_id'] = form['indicator_id'] and form['indicator_id'][0]
#        form['analytic_id'] = form['analytic_id'] and form['analytic_id'][0]
        state = form['state']
        emission_date_min = form['emission_date_min']
        emission_date_max = form['emission_date_max']

        # Getting finance documents by wizard parameters that match with model df.finance.document
        # Building Query - Financial Document Filter
        keys = ['currency_id', 'type_id', 'partner_id']

        query_doc = []
        for key, value in form.items():
            if key in keys and value:
                str_keys = "DOC.%s = %s" % (key, '%s' % (value) if isinstance(value, str) else value)
                query_doc.append(str_keys)
        where_finance_doc = ' WHERE ' + ' AND '.join(query_doc)

        # Building Query - Analytic Account and Indicator Wizard's
        indicator_id = form['indicator_id']
        analytic_id = form['analytic_id']

        if analytic_id or indicator_id:
            filter_indicator = ' AND THIS_LINE.indicator_id =  %s ' % (indicator_id) if indicator_id else ''
            filter_analytic = ' AND THIS_LINE.analytic_id =  %s ' % (analytic_id) if analytic_id else ''
            filter_analytic_indic = """ AND EXISTS(SELECT THIS_LINE.document_id
                                    FROM df_finance_document_line THIS_LINE
                                WHERE THIS_LINE.document_id = DOC.id %s %s) """ % (filter_indicator, filter_analytic)
            where_finance_doc += filter_analytic_indic

        # Building Query - Bank Accounts Wizard's
        account_banks = form['company_bank_account_ids']
        all_account_banks = form['bank_account_dummy_ids']
        account_bank_ids = False

        if all_account_banks and all_account_banks != '[]':
            if account_banks:
                account_bank_ids = str(tuple(account_banks)) if len(account_banks) > 1 else '(%s)' % (account_banks[0])
            else:
                account_bank_ids = "(" + all_account_banks[1:-1].replace("'", "") + ")"

        if account_bank_ids:
            where_finance_doc += ' AND DOC.company_bank_account_id in %s' % (account_bank_ids)

        # Building Query when category document's is empty in the wizard.
        # Put all categories which belong to bank and treasury
        categ_doc = form['type_id']
        if not categ_doc:
            categs = df_finance_report_wizard.get_document_categories(self, self.cr, self.uid, context=self.context)
            categ_ids = [str(cat[0]) for cat in categs]
            where_finance_doc += ' AND DOC.type_id in (%s) ' % (', '.join(categ_ids))

        # Building Query with date range specified in the wizard
        query_date = []
        if emission_date_min:
            query_date.append(" HISTORIC.state_date >= '%s'" % (emission_date_min))
        if emission_date_max:
            query_date.append(" HISTORIC.state_date <= '%s'" % (emission_date_max))

        # Working with states'
        filter_show_cancelled = ''
        all_state = dict(transit=False, processed=False, returned=True, expired=True, cancelled=True, deposited=False)
        STATES_DOC_REPORT = {
            'all': {'label': _('All'), 'states':all_state},
            'processed': {'label': _('Processed'), 'states': dict(processed=False, returned=True)},
            'issued': {'label': _('Issued(IT-P)'), 'states': dict(transit=False, processed=False, returned=True)},
            'expired': {'label': _('Expired'), 'states': dict(expired=True)},
            'transit': {'label': _('In Transit'), 'states': dict(transit=False, deposited=False)},
            'cancelled': {'label': _('Cancelled'), 'states': dict(cancelled=True)}
        }

        states_available = ["'%s'" % (key) for key in STATES_DOC_REPORT[state]['states'].keys()]
        # states_available = str(STATES_DOC_REPORT[state]['states'].keys())[1:-1]
        

        if state == 'issued' and form['no_cancelled']:
                filter_show_cancelled = """ AND DOC.state != 'cancelled' """

        # Adds query statements according to wizard state
        filter_state_doc = """ AND HISTORIC.state_key IN (%s) %s  """ \
                           % (', '.join(states_available), filter_show_cancelled)

        # Building final query date
        filter_date = ' AND ' + ' AND '.join(query_date) if query_date else ''

        #Working with terms
        where_payment_term = self.query_payment_term()
        if where_payment_term:
            join_DOC_FINANCE_TYPE = True
            join_DOC_FINANCE_CATEG = True

        # Working with Details
        filter_detail_debit_credit = ""
        detail_credit_debit = form['detail_credit_debit']

        if detail_credit_debit:
            join_DOC_FINANCE_CATEG = True
            filter_detail_debit_credit = " AND CATEG.nature = '%s' " % (detail_credit_debit)

        from_doc_finance_categ = """INNER JOIN df_finance_document_category CATEG
                                      ON (CATEG.id = DOC.type_id)""" if join_DOC_FINANCE_CATEG else ' '
        from_doc_finance_type = """INNER JOIN df_finance_document_type DOC_TYPE
                                      ON (DOC_TYPE.id = CATEG.type_id)""" if join_DOC_FINANCE_TYPE else ' '

        add_to_query = from_doc_finance_categ + \
                       from_doc_finance_type + \
                       where_finance_doc + \
                       where_payment_term + \
                       filter_date + \
                       filter_state_doc + \
                       filter_detail_debit_credit + \
                       " ORDER BY acc_number, DOC.emission_date,document_id ASC  "        
        
        doc_histories = self.get_history_docs_finance(add_to_query)

        if doc_histories:

            quit_duplicate_doc_ids = list(set([doc_history['document_id'] for doc_history in doc_histories]))
            doc_ids = str(tuple(quit_duplicate_doc_ids)) if len(quit_duplicate_doc_ids) > 1 \
                else '(%s)' % (quit_duplicate_doc_ids[0])

            attributes_doc = ['acronym', 'nature', 'code', 'emission_date', 'process', 'lot', 'cross_reference',
                              'state', 'partner_company']

            doc_details_by_id = self.get_finance_docs_details(attributes_doc, doc_ids)
            doc_lines_by_id = self.get_detail_lines(doc_ids,analytic_id,indicator_id)
            account_parent_details = self.get_accounts_parent_data(doc_ids)

            for doc_history in doc_histories:
                acc_number_parent = doc_history['acc_number_parent']
                del doc_history['acc_number_parent']

                acc_number = doc_history['acc_number']
                del doc_history['acc_number']

                use_account = acc_number_parent or acc_number

                if use_account not in doc_reports_by_account:
                    doc_reports_by_account[use_account] = account_parent_details[use_account]
                    doc_reports_by_account[use_account]['childs_account'] = dict()
                    doc_reports_by_account[use_account].update(dict_credit_debit.copy())

                if acc_number not in doc_reports_by_account[use_account]['childs_account']:
                    doc_reports_by_account[use_account]['childs_account'][acc_number] = dict()
                    doc_reports_by_account[use_account]['childs_account'][acc_number]['have_parent'] = \
                        acc_number_parent and True
                    doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'] = list()
                    doc_reports_by_account[use_account]['childs_account'][acc_number].update(dict_credit_debit.copy())

                doc_id = doc_history['document_id']
                del doc_history['document_id']

                element_doc = dict(doc_history)
                element_doc.update(doc_details_by_id[doc_id])
                first_detail_line = doc_lines_by_id[doc_id][0]

                state_histo = element_doc['state_key']
                doc_nature = element_doc['nature']

                credit_debit_first = dict_credit_debit.copy()
                write_credit_debit = 'credit'

                get_position_amount = STATES_DOC_REPORT['all']['states'][state_histo]

                if (doc_nature == 'credit' and get_position_amount) or \
                        (doc_nature == 'debit' and not get_position_amount):
                    write_credit_debit = 'debit'

                credit_debit_first[write_credit_debit] = first_detail_line['amount']

                element_doc.update(doc_lines_by_id[doc_id][0])  # first detail line
                element_doc.update(credit_debit_first)

                doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'].append(element_doc)

                if len(doc_lines_by_id[doc_id]) > 1:
                    for o in doc_lines_by_id[doc_id][1:]:
                        doc_only_line = dict().fromkeys(doc_details_by_id[doc_id].keys(), "")

                        credit_debit = dict_credit_debit.copy()
                        credit_debit[write_credit_debit] = o['amount']

                        doc_only_line.update(o)
                        doc_only_line.update(credit_debit)

                        doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'].append(doc_only_line)

                total_lines = reduce(lambda x, y: x + y['amount'], doc_lines_by_id[doc_id], 0.0)
                doc_reports_by_account[use_account]['childs_account'][acc_number][write_credit_debit] \
                    += total_lines
                doc_reports_by_account[use_account][write_credit_debit] += total_lines

            list_sum = doc_reports_by_account.values()

            general_total['credit'] = reduce(lambda x, y: x + y['credit'], list_sum, 0.0)
            general_total['debit'] = reduce(lambda x, y: x + y['debit'], list_sum, 0.0)

        # Setting general totals and currency in local context report's
        self.localcontext.update({'general_total': general_total, 'currency': currency_name})

        return doc_reports_by_account

report_sxw.report_sxw('report.df_finance_multi_query',
                      'df.finance.document', 'addons/df_finance/report/df_finance_multi.rml',
                      parser=df_finance_multi_query, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: