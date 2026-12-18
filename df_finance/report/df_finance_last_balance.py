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


class df_finance_last_balance(df_finance_report_commons, report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context):
        super(df_finance_last_balance, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'get_accounts': self._get_accounts,
            'STATUS': self.STATUS,
            'address_company': self.get_address_company,
            'wrap': self.wrap_word_with_out_spaces,
            'get_employee_position': self.get_employee_position
        })
        self.context = context.copy()
        
    def _get_accounts(self, form):
        doc_reports_accounts = {}
        dict_total = {'credit': 0.0, 'debit': 0.0,
                      'balance_initial_book': 0.0,
                      'balance_final_book': 0.0
        }
        general_total = dict_total.copy()
        
        # Getting values from wizard
        currency_name = form['currency_id'][1]
        emission_date_min = form['emission_date_min']
        emission_date_max = form['emission_date_max']
        account_banks = form['company_bank_account_ids']
        all_account_banks = form['bank_account_dummy_ids'] 
        group_by = form['group_by']  # bank or categ

        account_bank_ids = False
        if all_account_banks and all_account_banks != '[]':
            if account_banks:
                account_bank_ids = str(tuple(account_banks)) if len(account_banks) > 1\
                    else '(%s)' % (account_banks[0],)
            else:
                account_bank_ids = "(" + all_account_banks[1:-1].replace("'", "") + ")"

        if account_bank_ids:
            # Building Query with date range specified in the wizard
            query_date = []
            if emission_date_min:
                query_date.append(" HISTORIC.state_date >= '%s'" % (emission_date_min,))
            if emission_date_max:
                query_date.append(" HISTORIC.state_date <= '%s'" % (emission_date_max,))
        
            query_date = ' AND ' + ' AND '.join(query_date) if query_date else ''

            states_docs = "('transit','processed', 'returned', 'cancelled')"

            # Processing Details
            add_select_query = ""
            add_group_by = ""
            
            if group_by:
                if group_by == 'bank':
                    add_group_by = " , BANK_ACCOUNT.bank"
                    add_select_query = add_group_by + "  AS bank_id "
                    model = 'res.bank'
                    title_group = _('Banking Agency:')
                else:  # categ
                    add_group_by = " , BANK_ACCOUNT.state"
                    add_select_query = add_group_by + " AS categ_id "
                    model = 'res.partner.bank.type'
                    title_group = _('Banking Category:')
                
                self.localcontext.update({'title_group': title_group})                                

            query_account = """ SELECT 
                                    BANK_ACCOUNT.acc_number AS acc_number,
                                    BANK_ACCOUNT.holder AS holder,
                                    SUM( CASE WHEN (CATEG.nature = 'credit' 
                                                   AND  HISTORY.state_key not in ('returned','cancelled'))        
                                                   OR  (CATEG.nature = 'debit' 
                                                   AND HISTORY.state_key in ('returned','cancelled')) 
                                             THEN LINE.amount 
                                             ELSE 0.0
                                        END) AS credit,        
                                    SUM( CASE WHEN (CATEG.nature = 'debit' 
                                                   AND  HISTORY.state_key not in ('returned','cancelled'))        
                                                   OR  (CATEG.nature = 'credit' 
                                                   AND HISTORY.state_key in ('returned','cancelled')) 
                                             THEN LINE.amount 
                                             ELSE 0.0
                                        END) AS debit %s                        
                                FROM res_partner_bank BANK_ACCOUNT
                                LEFT JOIN df_finance_document DOC 
                                     ON (DOC.company_bank_account_id = BANK_ACCOUNT.id)
                                LEFT JOIN df_finance_document_category CATEG 
                                     ON (CATEG.id = DOC.type_id)
                                LEFT JOIN df_finance_state_historic HISTORY
                                     ON (HISTORY.finance_document_id = DOC.id AND HISTORY.state_key in %s %s )                              
                                LEFT JOIN  df_finance_document_line LINE 
                                     ON (LINE.document_id = DOC.id)                              
                                WHERE BANK_ACCOUNT.id in %s 
                                GROUP BY acc_number,  holder %s""" \
                                % (add_select_query, states_docs, query_date, account_bank_ids, add_group_by)
                                
            self.cr.execute(query_account)
            account_datas = self.cr.dictfetchall()
            
            if account_datas:
                accounts_available_balance = self.get_accounts_availability_balance(account_bank_ids,
                                                                                    emission_date_min, False)
                for account_data in account_datas:   
                    account_data['balance_initial_book'] = \
                        accounts_available_balance[account_data['acc_number']]['initial_availability']
                    account_data['balance_final_book'] =\
                        account_data['balance_initial_book'] - account_data['debit'] + account_data['credit']
                    
                    if group_by:
                        group_by_field = group_by + '_id'
                        group_by_field_key = account_data[group_by_field]
                        
                        del account_data[group_by_field]
                        if group_by_field_key not in doc_reports_accounts:
                            doc_reports_accounts[group_by_field_key] = {'accounts': []} 
                            details = self.get_model_details(self.cr, self.uid, self.context, model,
                                                             [group_by_field_key], ['code', 'name'])[group_by_field_key]
                            doc_reports_accounts[group_by_field_key].update(details)
                            doc_reports_accounts[group_by_field_key].update(dict_total.copy())
                            
                        doc_reports_accounts[group_by_field_key]['accounts'].append(account_data)

                        for key in dict_total.keys():
                            doc_reports_accounts[group_by_field_key][key] += account_data[key]

                    for key in dict_total.keys():
                        general_total[key] += account_data[key]

                doc_reports_accounts = doc_reports_accounts.items() if group_by else account_datas

        self.localcontext.update({'general_total': general_total, 'currency': currency_name})
        
        return doc_reports_accounts            

report_sxw.report_sxw('report.df_finance_last_balance',
                      'df.finance.document', 'addons/df_finance/report/df_finance_last_balance.rml',
                      parser=df_finance_last_balance, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
