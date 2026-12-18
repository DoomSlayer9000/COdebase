# -*- coding: utf-8 -*-
"""
Created on August, 2013
@author: ann
"""
import time
from osv import osv
from report import report_sxw
from tools.translate import _
from df_finance_report_commons import df_finance_report_commons
#from ..wizard.df_finance_report_wizard import STATES_DOC_REPORT
import copy


class df_finance_submayor(df_finance_report_commons, report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context):
        super(df_finance_submayor, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_finance_documents': self._get_finance_documents,
            'STATUS': self.STATUS,
            'address_company': self.get_address_company,
            'wrap': self.wrap_word_with_out_spaces,
            'get_employee_position': self.get_employee_position,
        })
        self.context = context.copy()

    def _get_finance_documents(self, form):
        doc_reports_by_account = {}
        availability_parent_account = {}
        join_DOC_FINANCE_CATEG = False
        join_DOC_FINANCE_TYPE = False
        dict_credit_debit = {'credit': 0.0, 'debit': 0.0}
        dict_totals = {'credit': 0.0,
                       'debit': 0.0,
                       'entry_egress_transit': {'credit': 0.0, 'debit': 0.0},
                       'entry_egress_cancelled': {'credit': 0.0, 'debit': 0.0}
        }
        general_total = copy.deepcopy(dict_totals)

        # Getting and setting values from wizard
        currency_id = form['currency_id'][0]
        currency_name = form['currency_id'][1]
        form['currency_id'] = currency_id
#        form['analytic_id'] = form['analytic_id'] and form['analytic_id'][0]
        emission_date_min = form['emission_date_min']
        emission_date_max = form['emission_date_max']

        # Building Query - Currency Filter
        where_finance_doc = "WHERE DOC.currency_id = %s" % (form['currency_id'],)

        # Building Query - Analytic Account Filter
        analytic_id = form['analytic_id']
        if analytic_id:
            filter_analytic_all = """ AND EXISTS(SELECT THIS_LINE.document_id
                                              FROM df_finance_document_line THIS_LINE            
                                              WHERE THIS_LINE.document_id = DOC.id  
                                                    AND THIS_LINE.analytic_id = %s) """ % (analytic_id,)
            where_finance_doc += filter_analytic_all

        # Building Query - Bank Accounts Wizard's
        account_banks = form['company_bank_account_ids']
        all_account_banks = form['bank_account_dummy_ids']
        account_bank_ids = False

        if all_account_banks and all_account_banks != '[]':
            if account_banks:
                account_bank_ids = str(tuple(account_banks)) if len(account_banks) > 1 else '(%s)' % (account_banks[0],)
            else:
                account_bank_ids = "(" + all_account_banks[1:-1].replace("'", "") + ")"

        if account_bank_ids:
            where_finance_doc += ' AND DOC.company_bank_account_id in %s' % (account_bank_ids,)

        # Building Query with date range specified in the wizard
        query_date = []

        if emission_date_min:
            query_date.append(" HISTORIC.state_date >= '%s' " % (emission_date_min,))
        if emission_date_max:
            query_date.append(" HISTORIC.state_date <= '%s' " % (emission_date_max,))

        if query_date:
            where_finance_doc += ' AND ' + ' AND '.join(query_date)

            #Working with terms
        where_payment_term = self.query_payment_term()
        if where_payment_term:
            join_DOC_FINANCE_TYPE = True
            join_DOC_FINANCE_CATEG = True

        from_doc_finance_categ = """ INNER JOIN df_finance_document_category CATEG 
                                      ON (CATEG.id = DOC.type_id) """ if join_DOC_FINANCE_CATEG else ' '

        from_doc_finance_type = """ INNER JOIN df_finance_document_type DOC_TYPE
                                      ON (DOC_TYPE.id = CATEG.type_id) """ if join_DOC_FINANCE_TYPE else ' '

        add_to_query = from_doc_finance_categ + \
                       from_doc_finance_type + \
                       where_finance_doc + \
                       where_payment_term + \
                       """ AND HISTORIC.state_key in ('transit','processed', 'returned', 'cancelled')
                           ORDER BY acc_number, DOC.emission_date,document_id ASC """           

        doc_histories = self.get_history_docs_finance(add_to_query)

        if doc_histories:
            quit_duplicate_doc_ids = list(set([doc_history['document_id'] for doc_history in doc_histories]))
            doc_ids = str(tuple(quit_duplicate_doc_ids)) if len(quit_duplicate_doc_ids) > 1 \
                else '(%s)' % (quit_duplicate_doc_ids[0],)

            attributes_doc = ['acronym', 'nature', 'code', 'emission_date',
                          'process', 'state', 'partner_company']

            doc_details_by_id = self.get_finance_docs_details(attributes_doc, doc_ids)
            doc_lines_by_id = self.get_detail_lines(doc_ids,analytic_id)
            account_parent_details = self.get_accounts_parent_data(doc_ids)

            account_available_balance = self.get_accounts_availability_balance(account_bank_ids, emission_date_min,
                                                                               analytic_id)
            for doc_history in doc_histories:
                acc_number_parent = doc_history['acc_number_parent']
                del doc_history['acc_number_parent']

                acc_number = doc_history['acc_number']
                del doc_history['acc_number']

                use_account = acc_number_parent or acc_number

                if use_account not in doc_reports_by_account:
                    doc_reports_by_account[use_account] = dict()

                    # Set details of account
                    doc_reports_by_account[use_account] = account_parent_details[use_account]

                    # Initialize children account
                    doc_reports_by_account[use_account]['childs_account'] = dict()

                    # Initialize totals of parent account
                    doc_reports_by_account[use_account].update(copy.deepcopy(dict_totals))

                if acc_number not in doc_reports_by_account[use_account]['childs_account']:
                    # Add account child to account parent
                    doc_reports_by_account[use_account]['childs_account'][acc_number] = dict()

                    doc_reports_by_account[use_account]['childs_account'][acc_number]['have_parent'] \
                        = acc_number_parent and True
                    doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'] = list()
                    doc_reports_by_account[use_account]['childs_account'][acc_number].update(copy.deepcopy(dict_totals))

                    # Set initial balance and initial availability for child account
                    doc_reports_by_account[use_account]['childs_account'][acc_number].update(
                        account_available_balance[acc_number])

                doc_id = doc_history['document_id']
                del doc_history['document_id']

                element_doc = dict(doc_history)
                element_doc.update(doc_details_by_id[doc_id])
                first_detail_line = doc_lines_by_id[doc_id][0]

                state_histo = element_doc['state_key']
                doc_nature = element_doc['nature']

                credit_debit_first = dict_credit_debit.copy()
                write_credit_debit = 'credit'

                all_state = dict(transit=False, processed=False, returned=True, expired=True, cancelled=True, deposited=False)
                STATES_DOC_REPORT = {'all': {'label': _('All'), 'states':all_state}}
                get_position_amount = STATES_DOC_REPORT['all']['states'][state_histo]

                if (doc_nature == 'credit' and get_position_amount) or (doc_nature == 'debit'
                                                                        and not get_position_amount):
                    write_credit_debit = 'debit'

                credit_debit_first[write_credit_debit] = first_detail_line['amount']

                element_doc.update(doc_lines_by_id[doc_id][0])  # first detail line
                element_doc.update(credit_debit_first)

                if not doc_reports_by_account[use_account]['childs_account'][acc_number]['docs']:
                    element_doc['availability'] = account_available_balance[acc_number]['initial_availability']\
                                                  + element_doc['credit'] - element_doc['debit']
                else:
                    element_doc['availability'] = \
                        doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'][-1]['availability'] \
                        + element_doc['credit'] - element_doc['debit']

                doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'].append(element_doc)

                if len(doc_lines_by_id[doc_id]) > 1:
                    for o in doc_lines_by_id[doc_id][1:]:
                        doc_only_line = dict().fromkeys(doc_details_by_id.keys(), "")

                        credit_debit = dict_credit_debit.copy()
                        credit_debit[write_credit_debit] = o['amount']

                        doc_only_line.update(o)
                        doc_only_line.update(credit_debit)

                        before_availability = \
                            doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'][-1]['availability']

                        doc_only_line['availability'] = before_availability \
                                                        + doc_only_line['credit'] - doc_only_line['debit']

                        doc_reports_by_account[use_account]['childs_account'][acc_number]['docs'].append(doc_only_line)

                total_lines = reduce(lambda x, y: x + y['amount'], doc_lines_by_id[doc_id], 0.0)

                doc_reports_by_account[use_account]['childs_account'][acc_number][write_credit_debit] += total_lines

                doc_reports_by_account[use_account][write_credit_debit] += total_lines

                general_total[write_credit_debit] += total_lines

                if element_doc['state'] in ('transit', 'cancelled'):
                    write_entry_egress = 'entry_egress_transit' if element_doc['state'] == 'transit' \
                        else 'entry_egress_cancelled'

                    doc_reports_by_account[use_account]['childs_account'][acc_number][write_entry_egress][
                        write_credit_debit] \
                        += total_lines

                    doc_reports_by_account[use_account][write_entry_egress][write_credit_debit] += total_lines

                    general_total[write_entry_egress][write_credit_debit] += total_lines

            availability_parent_account = dict.fromkeys(doc_reports_by_account.keys(), 0.0)

            # Availability for parent account 
            for account_parent_key in doc_reports_by_account.keys():
                children_accounts = doc_reports_by_account[account_parent_key]['childs_account']
                for account_child in children_accounts.keys():
                    availability_parent_account[account_parent_key] \
                        += children_accounts[account_child]['docs'][-1]['availability']

        # Setting currency in local context report's
        self.localcontext.update({'general_total': general_total, 'currency': currency_name,
                                  'availability_parent_account': availability_parent_account})

        return doc_reports_by_account


report_sxw.report_sxw('report.df_finance_submayor',
                      'df.finance.document', 'addons/df_finance/report/df_finance_submayor.rml',
                      parser=df_finance_submayor, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
