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


class df_finance_last_statement(df_finance_report_commons, report_sxw.rml_parse):
    
    def __init__(self, cr, uid, name, context):
        super(df_finance_last_statement, self).__init__(cr, uid, name, context=context)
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
        dict_total = {'balance_initial_bank': 0.0,
                      'credit': 0.0,
                      'debit': 0.0,
                      'balance_final_bank': 0.0,
                      'balance_initial_book': 0.0,
                      'transit_egress': 0.0,
                      'transi_entry': 0.0,
                      'cancell_egress': 0.0,
                      'cancell_entry': 0.0,
                      'balance_final_book': 0.0,
                      'surcharge': 0.0,
                      'balance_real_book': 0.0}

        general_total = dict_total.copy()
        
        # Getting and setting values from wizard
        currency_name = form['currency_id'][1]
        account_banks = form['company_bank_account_ids']
        all_account_banks = form['bank_account_dummy_ids']
        group_by = form['group_by']  # bank or categ
        percent_surcharge = form['percent_surcharge']
        show_cancel = form['show_cancel']
        # Getting bank accounts ids to look for
        account_bank_ids = False
        if all_account_banks and all_account_banks != '[]':
            if account_banks:
                account_bank_ids = str(tuple(account_banks)) if len(account_banks) > 1 else '(%s)' % (account_banks[0])
            else:
                account_bank_ids = "(" + all_account_banks[1:-1].replace("'", "") + ")"
                
        if account_bank_ids:
            add_select_query = ""

            if group_by:
                if group_by == 'bank':
                    add_select_query = " , BANK_ACCOUNT.bank  AS bank_id "
                    model = 'res.bank'
                    title_group = _('Banking Agency:')
                else:  # categ
                    add_select_query = " , BANK_ACCOUNT.state AS categ_id "
                    model = 'res.partner.bank.type'
                    title_group = _('Banking Category:')
                
                self.localcontext.update({'title_group': title_group})             

            # Building query to get details about accounts and statements
            query_account_statement = """ SELECT  DISTINCT ON (BANK_ACCOUNT.id)
                                                  BANK_ACCOUNT.acc_number AS acc_number,BANK_ACCOUNT.id as account_id,
                                                  BANK_STATEMENT.date_statement AS date_statement,
                                                  BANK_STATEMENT.statement_number AS statement_number,
                                                  BANK_STATEMENT.balance_start AS balance_initial_bank,
                                                  BANK_STATEMENT.total_debits AS debit,
                                                  BANK_STATEMENT.total_credits AS credit,
                                                  BANK_STATEMENT.balance_end_bank AS balance_final_bank %s
                                           FROM account_bank_statement BANK_STATEMENT
                    INNER JOIN res_partner_bank BANK_ACCOUNT ON (BANK_ACCOUNT.id = BANK_STATEMENT.account_select )
                    WHERE BANK_STATEMENT.account_select in %s
                    ORDER BY BANK_ACCOUNT.id ASC, BANK_STATEMENT.date_statement DESC
                    """ % (add_select_query, account_bank_ids)
            
            self.cr.execute(query_account_statement)
            account_statement_datas = self.cr.dictfetchall()
        
            if account_statement_datas:
                states = ["'transit'", "'deposited'"]
                add_select = ""
                add_from = ""
                if show_cancel: 
                    states.append("'cancel'") 
                    add_select = """ , SUM(CASE 
                                                WHEN DOC.state = 'cancelled' AND CATEG.nature = 'debit' 
                                                THEN LINE.amount
                                               ELSE 0.0
                                            END) AS cancell_egress, 
                                        SUM(CASE 
                                                WHEN DOC.state = 'cancelled' AND CATEG.nature = 'credit' 
                                                THEN LINE.amount
                                               ELSE 0.0
                                            END) AS cancell_entry """
                    add_from = """ INNER JOIN  df_finance_document_category CATEG 
                                         ON (CATEG.id = DOC.type_id) """
  
                states_str = ' , '.join(states)  
                
                # Build query to get egress and entries for documents with state = transit and cancelled
                query_transit_cancell = """ SELECT BANK_ACCOUNT.acc_number,  
                                                   SUM(CASE WHEN DOC.state = 'transit'
                                                        THEN LINE.amount
                                                        ELSE 0.0
                                                        END)  AS transit_egress,
                                                   SUM(CASE WHEN DOC.state = 'deposited'
                                                        THEN LINE.amount
                                                        ELSE 0.0
                                                        END)  AS transit_entry %s                                                 
                                            FROM df_finance_document DOC
                                            INNER JOIN res_partner_bank BANK_ACCOUNT
                                                       ON (BANK_ACCOUNT.id = DOC.company_bank_account_id) %s
                                            LEFT JOIN  df_finance_document_line LINE 
                                                       ON (LINE.document_id = DOC.id)  
                                            WHERE DOC.company_bank_account_id in %s AND DOC.state in (%s)
                                            GROUP BY BANK_ACCOUNT.acc_number  """ \
                                        % (add_select, add_from, account_bank_ids, states_str)
                                       
                self.cr.execute(query_transit_cancell)
                result_transit_cancell = self.cr.dictfetchall()
            
                account_t_c_docs = {}
                for r_transit_cancell in result_transit_cancell:
                    acc_number = r_transit_cancell['acc_number']
                    del r_transit_cancell['acc_number']
                    account_t_c_docs[acc_number] = r_transit_cancell
 
                for statement_data in account_statement_datas:
                    if account_t_c_docs:
                        statement_data.update(account_t_c_docs[statement_data['acc_number']])
                    availability = self.get_accounts_availability_balance("(" + str(statement_data['account_id']) + ")",
                                                                          statement_data['date_statement'], False)
                    if availability:
                        statement_data['balance_initial_book'] = availability.values()[0]['initial_availability']  
                        statement_data['balance_final_book'] = statement_data['balance_initial_book'] \
                                                               - statement_data['transit_egress'] \
                                                               + statement_data['transit_entry'] \
                                                               if 'transit_egress' in statement_data and \
                                                               'transit_entry' in statement_data else 0.00
                    if percent_surcharge:
                        statement_data['surcharge'] = (percent_surcharge * statement_data['transit_egress']) / 100.0
                        statement_data['balance_real_book'] = \
                            statement_data['balance_final_book'] - statement_data['surcharge']
                        
                    else:
                        statement_data['surcharge'] = 0.0
                        if 'balance_final_book' in statement_data:
                            statement_data['balance_real_book'] = statement_data['balance_final_book']
                        
                    if group_by:
                        group_by_field = group_by + '_id'
                        group_by_field_key = statement_data[group_by_field]
                        del statement_data[group_by_field]
                        
                        if group_by_field_key not in doc_reports_accounts:
                            doc_reports_accounts[group_by_field_key] = {'accounts': []}
                            details = self.get_model_details(self.cr, self.uid, self.context,
                                                             model, [group_by_field_key], ['code', 'name'])
                            doc_reports_accounts[group_by_field_key].update(details[group_by_field_key])
                            doc_reports_accounts[group_by_field_key].update(dict_total.copy())
                            
                        doc_reports_accounts[group_by_field_key]['accounts'].append(statement_data)
                        
                        for key in dict_total.keys():
                            doc_reports_accounts[group_by_field_key][key] += statement_data.get(key,0)
                        
                    for key in dict_total.keys():
                        general_total[key] += statement_data.get(key,0)

                doc_reports_accounts = doc_reports_accounts.items() if group_by else account_statement_datas

        self.localcontext.update({'general_total': general_total, 'currency': currency_name})
        return doc_reports_accounts
                                       
report_sxw.report_sxw('report.df_finance_last_statement',
                      'df.finance.document', 'addons/df_finance/report/df_finance_last_statement.rml',
                      parser=df_finance_last_statement, header=False)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
