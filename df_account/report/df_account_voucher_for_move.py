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
'''
    This file contains the code to print the "Voucher for Move" Report
'''
import time
from tools.translate import _
from report import report_sxw
import pooler
from osv import fields, osv


class df_account_voucher_for_move(report_sxw.rml_parse):
    '''
    This is the class who obtains and process the necessary 
    data to show in the report document.            
    '''
    def __init__(self, cr, uid, name, context=None):
        '''
        Function __init__: Function to be used by rml file to obtain
        the document style, static data and basic information to be shown 
        in PDF document.
        '''
        super(df_account_voucher_for_move, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,            
            'get_company_name': self._get_company_name,
            'get_company_nae': self._get_company_nae,            
            'get_company_reeup': self._get_company_reeup,
            'get_number': self._get_number,
            'get_journal': self._get_journal,
            'get_reference': self._get_reference,            
            'get_period': self._get_period,          
            'get_date': self._get_date,
            'get_moves': self._get_moves,
            'get_description': self._get_description,
            'get_made_by': self._get_made_by,
            'get_annotated_by': self._get_annotated_by,
            'get_total_debit' : self._get_total_debit,            
            'get_total_credit' : self._get_total_credit,

        })
        
    def _get_total_credit(self, data):
        '''
        Function _get_total_credit: Gives the total credit for the current account move searching on its account move line.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a total credit.
                type: float
        '''
        credit = 0.0
        if data.get('form', False) and data['form'].get('id', False):
            move_id = data['form']['id']           
            move_lines_ids = self.pool.get('account.move.line').search(self.cr, self.uid, [('move_id', '=', move_id)])
            move_lines_objs = self.pool.get('account.move.line').browse(self.cr, self.uid, move_lines_ids) 
            for move_line in move_lines_objs:
                credit = credit + move_line.credit
        return credit  
                
    def _get_total_debit(self, data):
        '''
        Function _get_total_debit: Gives the total debit for the current account move searching on its account move line.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a total debit.
                type: float
        '''
        debit = 0.0
        if data.get('form', False) and data['form'].get('id', False):
            move_id = data['form']['id']           
            move_lines_ids = self.pool.get('account.move.line').search(self.cr, self.uid, [('move_id', '=', move_id)])
            move_lines_objs = self.pool.get('account.move.line').browse(self.cr, self.uid, move_lines_ids) 
            for move_line in move_lines_objs:
                debit = debit + move_line.debit
        return debit
        
    def _get_annotated_by(self, data):
        '''
        Function _get_annotated_by: Gives the user name who posted the current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a user name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('id', False):
            move_id = data['form']['id']                  
            move_obj = self.pool.get('account.move').browse(self.cr, self.uid, move_id) 
            return move_obj.write_uid.name
        return ''
        
    def _get_made_by(self, data):
        '''
        Function _get_made_by: Gives the user name who made the current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a user name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('id', False):
            move_id = data['form']['id']                  
            move_obj = self.pool.get('account.move').browse(self.cr, self.uid, move_id) 
            return move_obj.create_uid.name
        return ''
        
    def _get_description(self, data):
        '''
        Function _get_description: Gives the description of current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a description.
                type: string
        '''
        if data.get('form', False) and data['form'].get('narration', False):
            description = data['form']['narration']                  
            return description
        return ''    
        
    def _get_moves(self, data):
        '''
        Function _get_moves: Gives the list of account move line that belongs to current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a list of account move line.
                type: list
        '''
        if data.get('form', False) and data['form'].get('line_id', False):
            lines = data['form']['line_id']                  
            return self.pool.get('account.move.line').browse(self.cr, self.uid, lines)
        return ''

    def _get_date(self, data):
        '''
        Function _get_date: Gives the current date.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a date.
                type: string
        '''
        if data.get('form', False) and data['form'].get('date', False):
            date = data['form']['date']                  
            return date
        return ''
    
    def _get_period(self, data):
        '''
        Function _get_period: Gives the period of current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a period name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('period_id', False):
            period = data['form']['period_id']                  
            return period[1]
        return ''
                
    def _get_reference(self, data):
        '''
        Function _get_reference: Gives the reference of current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a reference.
                type: string
        '''
        if data.get('form', False) and data['form'].get('ref', False):
            reference = data['form']['ref']      
            return reference
        return ''
        
    def _get_journal(self, data):
        '''
        Function _get_journal: Gives the journal name of current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a journal name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('journal_id', False):
            journal = data['form']['journal_id'] 
            return journal[1]
        return ''

    def _get_number(self, data):
        '''
        Function _get_number: Gives the number of current account move.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a account move number.
                type: string
        '''
        if data.get('form', False) and data['form'].get('name', False):
            number = data['form']['name']      
            return number
        return ''
        
    def _get_company_reeup(self, data):
        '''
        Function _get_company_reeup: Returns the REEUP code of the company.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a REEUP code.
                type: string
        '''       
        if data.get('form', False) and data['form'].get('company_id', False):
            company = data['form']['company_id']
            company_id = company[0]            
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).reup_code 
        return ''

    def _get_company_name(self, data):
        '''
        Function _get_company_name: Returns the company name.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a company name.
                type: string
        '''
        if data.get('form', False) and data['form'].get('company_id', False):
            company = data['form']['company_id']
            company_id = company[0]            
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).name
        return ''
    
    def _get_company_nae(self, data):
        '''
        Function _get_company_nae: Returns the NAE code of the company.
        @param data: the form arguments from Wizard like chart_account_id,
                    filter and others.
                    type: dictionary
                    default value: False           
        @return: Returns a NAE code.
                type: string
        '''
        if data.get('form', False) and data['form'].get('company_id', False):
            company = data['form']['company_id']
            company_id = company[0]            
            return self.pool.get('res.company').browse(self.cr, self.uid, company_id).nae
        return ''

report_sxw.report_sxw('report.df_account_voucher_for_move',
          'account.move',
          'addons/df_account/report/df_account_voucher_for_move.rml',
          parser=df_account_voucher_for_move, header="internal landscape")
