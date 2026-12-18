# -*- coding: utf-8 -*-
"""
Created on August, 2013
@author: ann
"""
import time
from osv import osv
from tools.translate import _
from df_finance_report_commons import df_finance_report_commons
#from ..wizard.df_finance_report_wizard import STATES_DOC_REPORT
import openerp.pooler as pooler
from report import report_sxw
from xlwt import Workbook, easyxf

all_state = dict(transit=False, processed=False, returned=True, expired=True, cancelled=True, deposited=False)
STATES_DOC_REPORT = {
   'all': {'label': _('All'), 'states':all_state},
   'processed': {'label': _('Processed'), 'states': dict(processed=False, returned=True)},
   'issued': {'label': _('Issued(IT-P)'), 'states': dict(transit=False, processed=False, returned=True)},
   'expired': {'label': _('Expired'), 'states': dict(expired=True)},
   'transit': {'label': _('In Transit'), 'states': dict(transit=False, deposited=False)},
   'cancelled': {'label': _('Cancelled'), 'states': dict(cancelled=True)}
}

class Node(object):
    def __init__(self, data):
        self.data = data
        self.children = list()
        self.level = None

    def add_child(self, obj):
        self.children.append(obj)
        
    def show(self, tree):
        if tree: print tree.data, tree.level
        for node in tree.children:
            self.show(node)
            
    def count_nodes_update_level(self, tree, level = 0):
        count = 0
        if tree: 
            count += 1
            tree.level = level
        for node in tree.children:  
            count += self.count_nodes_update_level(node, tree.level + 1)
        return count    

class df_finance_carrying_indicator(df_finance_report_commons):
    
    def __init__(self, cr, uid, context):
        self.cr = cr
        self.uid = uid
        self.context = context
        #self.address_company = self.get_address_company()
        #self.employee_position = self.get_employee_position()

    def _get_company(self):
        pool = pooler.get_pool(self.cr.dbname)
        user = pool.get('res.users').browse(self.cr, self.uid, self.uid, context = self.context)
        company = user.company_id
        return company

    def _build_tree_indicator(self, all_parents, indicators, root_node, obj_indicator, accounts_amount):
        for parent in all_parents:
            if parent in indicators:
                name_ind = indicators[parent]['indicator_name']
                value_ind = indicators[parent]['accounts']
                child_ids = False  
            else:
                data_ind = obj_indicator.read(self.cr, self.uid, parent, ['name','child_ids'], context=self.context)
                name_ind = data_ind['name']
                value_ind = accounts_amount.copy()
                child_ids = data_ind['child_ids']
                
            node_ind = Node({'id': parent, 'name': name_ind, 'accounts': value_ind})
            root_node.add_child(node_ind)
            
            if child_ids:
                self._build_tree_indicator(child_ids, indicators, node_ind, obj_indicator, accounts_amount)
         
        return root_node 
  
    def _fill_xls_with_tree(self, tree, sheet1, account_keys, iterator_row, list_account, style_rows, bigger_str_first_row_list, rml_parse):
        if tree and tree.data['id'] != 0 : 
            total_amount = sum(tree.data['accounts'].values())
            if total_amount != 0:
                pos_row = iterator_row.next()[1]
                name_indicator = tree.data['name']
                name_indicator = name_indicator if name_indicator.isupper() else name_indicator.upper()
                sheet1.write(pos_row, 0 , name_indicator, style_rows) # Write Indicator
                list_account[0] +=1
                len_name_indicator = len(name_indicator)
                if len_name_indicator > bigger_str_first_row_list[0]:
                    bigger_str_first_row_list[0] = len_name_indicator

                total_amount_format = rml_parse.formatLang(total_amount)
                sheet1.write(pos_row, len(account_keys) + 1, total_amount_format, style_rows)
                sheet1.row(pos_row).level = tree.level
                
                for i, account_id in enumerate(account_keys):
                    amount = tree.data['accounts'].get(account_id,0)
                    amount_format = rml_parse.formatLang(amount)
                    sheet1.write(pos_row, i+1, amount_format, style_rows) # Write Amount               
                
        for node in tree.children:
            self._fill_xls_with_tree(node, sheet1, account_keys, iterator_row, list_account, style_rows, bigger_str_first_row_list, rml_parse)
            
        return list_account[0]


    def _update_tree_sum(self, tree, accounts_amount, level = 0 ):
        sum_acc = dict.fromkeys(accounts_amount.keys(),0)
        temp = tree.data['accounts']
        if not tree.children: return temp
        for node in tree.children:
            update_sum = self._update_tree_sum(node, accounts_amount)
            sum_acc = {k: sum_acc.get(k,0) +  update_sum.get(k,0) for k in accounts_amount.keys()}
        if tree.children:
            tree.data['accounts'] = sum_acc
        return  { k: sum_acc[k] + temp[k] for k in sum_acc.keys()} 
   
    def get_xls_indicator_report(self, form):
        # Getting datas from wizard
        pool = pooler.get_pool(self.cr.dbname)
        
        currency_name = form['currency_id'][1]
        detail_flow = form['detail_flow']
        
        title_doc = _('Processed Documents') if detail_flow == 'processed' else _('Issued Documents')
        states_available = str(STATES_DOC_REPORT[detail_flow]['states'].keys()) 
        states_available = "(%s)" % (str(states_available)[1:-1])
        
        detail_analytic_acc = form['detail_analytic_account']
        emission_date_min = form['emission_date_min']
        emission_date_max = form['emission_date_max']        

        account_banks = form['company_bank_account_ids']
        all_account_banks = form['bank_account_dummy_ids']
        account_bank_ids = "(-1,-1)"

        if all_account_banks and all_account_banks != '[]':
            if account_banks:
                account_bank_ids = str(tuple(account_banks)) if len(account_banks) > 1 else '(%s)' % (account_banks[0],)
            else:
                account_bank_ids = "(" + all_account_banks[1:-1].replace("'", "") + ")"
                
        analytic_accounts = form['analytic_account_ids']
        all_analytic_accounts = form['analytic_account_dummy_ids']
        analytic_account_ids = "(-1,-1)" 

        if all_analytic_accounts and all_analytic_accounts != '[]':
            if analytic_accounts:
                analytic_account_ids = str(tuple(analytic_accounts)) if len(analytic_accounts) > 1 else '(%s)' % (analytic_accounts[0],)
            else:
                analytic_account_ids = "(" + all_analytic_accounts[1:-1].replace("'", "") + ")"                
                
        add_select = ""
        add_from = ""
        add_where = ""
        add_group_by = " , acc_id, acc_name "

        
        if detail_analytic_acc: # detail by analytic account
            add_select = """ , ANALYTIC_ACC.id as acc_id,
                               (CASE WHEN ANALYTIC_ACC.code IS NOT NULL 
                                     THEN ANALYTIC_ACC.code
                                     ELSE ANALYTIC_ACC.name
                                END) AS acc_name """
            add_from = " LEFT JOIN account_analytic_account ANALYTIC_ACC ON (ANALYTIC_ACC.id = RESULT.analytic_id) "

        else: # Detail by bank account
            add_select = " , BANK_ACCOUNT.id as acc_id, BANK_ACCOUNT.denomination as acc_name "
            add_from = " INNER JOIN res_partner_bank BANK_ACCOUNT ON (BANK_ACCOUNT.id = RESULT.company_bank_account_id) "
 
        query_date = []
        if emission_date_min:
            query_date.append(" HISTORY.state_date >= '%s' " % (emission_date_min,))
        if emission_date_max:
            query_date.append(" HISTORY.state_date <= '%s' " % (emission_date_max,))
        if query_date:
            add_where += ' AND ' + ' AND '.join(query_date)
        
        query = """ SELECT RESULT.indicator_id, RESULT.indicator_name, RESULT.parent_indic_id,
                          SUM (CASE WHEN (RESULT.doc_nature = 'credit' AND RESULT.state_key_exclude = 'invert')
                                         OR (RESULT.doc_nature = 'debit' AND RESULT.state_key_exclude = 'no_invert')
                                   THEN - RESULT.amount
                                    ELSE RESULT.amount END) AS amount_indicat %s
                    FROM (SELECT DISTINCT ON (DOC.id ,state_key_exclude) 
                                   DOC.company_bank_account_id,
                                   LINE.analytic_id,
                                   LINE.indicator_id, INDICATOR.name as indicator_name,
                                   INDICATOR.parent_id AS parent_indic_id,
                                   (CASE WHEN HISTORY.state_key = 'returned'
                                      THEN 'invert'
                                      ELSE 'no_invert'
                                   END) as state_key_exclude,
                            LINE.amount ,
                            CATEG.nature as doc_nature        
                       FROM df_finance_document DOC
                       INNER JOIN df_finance_document_category CATEG ON (CATEG.id = DOC.type_id)
                       INNER JOIN df_finance_document_line LINE ON (LINE.document_id = DOC.id)
                       INNER JOIN df_finance_state_historic HISTORY ON (HISTORY.finance_document_id = DOC.id) 
                       INNER JOIN df_indicator INDICATOR ON (INDICATOR.id = LINE.indicator_id) 
                       WHERE DOC.company_bank_account_id in %s 
                             AND LINE.analytic_id is NOT NULL AND LINE.analytic_id in %s
                            AND HISTORY.state_key in %s  %s) RESULT %s
                   GROUP BY RESULT.indicator_id, RESULT.indicator_name,RESULT.parent_indic_id %s
                   ORDER BY  RESULT.parent_indic_id, RESULT.indicator_id """ % (add_select,  
                             account_bank_ids, analytic_account_ids, 
                             states_available, add_where, add_from, add_group_by)
        
        self.cr.execute(query)
        indicator_datas = self.cr.dictfetchall()

        obj_indicator = pool.get('df.indicator')
        indicators = {}
        account_bank_or_analytic = {}
        
        all_parents = set()
        
        for indic in indicator_datas:
            parent_id = indic['parent_indic_id']
            if indic['indicator_id'] not in indicators:
                while parent_id:
                    parent_root = parent_id
                    res = obj_indicator.read(self.cr, self.uid, parent_id, ['parent_id'], context=self.context)
                    parent_id = res and res['parent_id'] and res['parent_id'][0]
     
                all_parents.add(parent_root)           
                
                indicator_id = indic['indicator_id']
                indicators[indicator_id] = dict({'indicator_name': indic['indicator_name'], 'accounts': dict()})

            account_id = indic['acc_id']
            account_name = indic['acc_name']
            account_ind_amount = indic['amount_indicat']

            indicators[indicator_id]['accounts'][account_id] = account_ind_amount    
            
            if account_id not in account_bank_or_analytic:
                account_bank_or_analytic[account_id] = account_name
        
        
        account_keys = account_bank_or_analytic.keys()
        account_dir_init = dict.fromkeys(account_keys, 0)

        node = Node({'id': 0, 'name':'Root', 'accounts': account_dir_init })
        
        tree = self._build_tree_indicator(all_parents, indicators, node, obj_indicator, account_dir_init.copy())
        self._update_tree_sum(tree,account_dir_init.copy()) 
        
        children_inmediately = tree.children
        account_totals = account_dir_init.copy()
        
        for child in children_inmediately:
            id_ind = child.data['id']
            outcome = obj_indicator.read(self.cr, self.uid, id_ind, ['outcome'], context=self.context)['outcome']
            for acc_id, acc_value in child.data['accounts'].items():
                if outcome:
                    account_totals[acc_id] -= acc_value
                else:
                    account_totals[acc_id] += acc_value

        
       
        # Defining style
        style_rows = easyxf('font: height 200, name Arial;')
        style_rows_wrap = easyxf('font: height 200, name Arial;'
                                 'align: wrap true;')
        style_header_colums = easyxf('font: bold true, height 200, name Arial;')
        style_title = easyxf('font: bold true, height 300, name Arial;'
                             'align: vertical center;'
                             ) 
        space = "                                                                 "
        
        book = Workbook() # Workbook(encoding='utf-8')
        
        title_report = _("Execution for Financial Indicators") 
        sheet1 = book.add_sheet("sheet1")
        sheet1.write_merge(0,0,0,16,"")
    
        # Write Enterprise Datas
        company = self._get_company()
        space_header = "                                                                 "
        
        logo = company.logo
        
        from PIL import Image
        import io, StringIO
        
        image_stream = io.BytesIO(logo.decode('base64'))
        img = Image.open(image_stream).convert("RGB")
        size = (150, 85)
        img = img.resize(size, Image.ANTIALIAS)       
        #mg = img.resize((width, height), Image.ANTIALIAS) 
        #img.thumbnail(size,Image.ANTIALIAS)
        img_stream = StringIO.StringIO()
        img.save(img_stream, "bmp")        
        
        self.extend_process_bitmap_xlwt()

        sheet1.insert_bitmap(img_stream, 0, 0)# Write logo
        
        built_code = (company.reup_code and company.company_registry) \
                      and company.reup_code + '-' + company.company_registry or \
                      company.reup_code or company.company_registry or ''
        code = space_header + built_code
        enterprise = space_header + company.name
        address = space_header + self.get_address_company(company)

        build_telef = ', '.join( [ x for x in [company.phone, company.phone2, company.phone3] if x ] )
        telef = _('Telephone: ') + (build_telef or '---') 
        fax = _('Fax: ') + (company.fax or '---')
        contact = space_header + telef + '   ' + fax

        fields = [code, enterprise, address, contact]
        for i, field in enumerate(fields):
            sheet1.write_merge(i+1,i+1,0,16, field, style_header_colums)
            
        pos_row = len(fields) + 3
        sheet1.write_merge(pos_row-2, pos_row, 0, 16, space + title_report, style_title)
        pos_row +=1
        
        rml_parse = report_sxw.rml_parse(self.cr, self.uid, 'rml_parse')
        
        # Write Currency:   To:     From:
        to_date = emission_date_min and rml_parse.formatLang(emission_date_min, date= True) or '---'
        from_date = emission_date_max and rml_parse.formatLang(emission_date_max, date= True) or '---'   
        currency_date = _('Currency: ') + currency_name + "   " + _('To: ') + to_date + "   " +  _('From: ') + from_date
        sheet1.write_merge(pos_row, pos_row, 0, 16, title_doc + space + currency_date, style_header_colums)
        pos_row +=1
        
        header_first = _('Finance Indicators')
        header_last = _('Total')
        
        bigger_str_first_row = len(header_first)
        
        sheet1.write(pos_row, 0, header_first, style_header_colums)
    
        # Create columns header
        account_bank_or_analytic_values = account_bank_or_analytic.values()
        for i, val in enumerate(account_bank_or_analytic_values):
            len_val = len(val) 
            sheet1.write(pos_row, i+1, val, style_header_colums)
            sheet1.col(i+1).width = (len_val + 2) * 256
            
        sheet1.write(pos_row,len(account_bank_or_analytic) + 1, header_last, style_header_colums)
        len_tree = tree.count_nodes_update_level(tree) - 1 # No count root node
        init_row = pos_row + 1
        last_row = init_row + len_tree
        iterator_row = enumerate(range(init_row, init_row + len_tree))
        list_account = [0]
        bigger_str_first_row_list = [bigger_str_first_row]
        count_indics_with_accounts = self._fill_xls_with_tree(tree, sheet1, account_keys, iterator_row,list_account, style_rows, bigger_str_first_row_list, rml_parse)
        sheet1.col(0).width = (bigger_str_first_row_list[0] + 10) * 256 
        
        last_row = init_row + count_indics_with_accounts 
        
        sheet1.write(last_row, 0, _('General Totals'), style_header_colums)
        
        for i, val in enumerate(account_totals.values()):
            sheet1.write(last_row, i+1, rml_parse.formatLang(val))
        
        last_row += 2
        
        style_header_foot = easyxf('font: bold true, height 200, name Arial;'
                                     'pattern: pattern solid, fore-colour grey25;')       
        
        sheet1.write(last_row, 0, _('NOTES'), style_header_foot)
        sheet1.write_merge(last_row, last_row, 1, 7, _('MADE BY'), style_header_foot)
        sheet1.write_merge(last_row + 1 , last_row + 3, 0, 0, form['notes'] or '', style_rows_wrap)
        
        name = _('NAME: ')
        position = _('POSITION: ')
        date = _('DATE: ')
        signature = _('SIGNATURE: ')
        
        name_user = self.get_user_name(pool) or ''
        position_user = self.get_employee_position(pool) or ''
        

        current_day = rml_parse.formatLang(time.strftime('%Y-%m-%d'),date=True)
        
        sheet1.write_merge(last_row + 1, last_row + 1, 1, 7, name + name_user)
        sheet1.write_merge(last_row + 2, last_row + 2, 1, 7, position + position_user)
        sheet1.write_merge(last_row + 3, last_row + 3, 1, 7, date + current_day + '  '+ signature)
        
        last_row += 4
        
        sheet1.write(last_row, 0, _('REVISED BY'), style_header_foot)
        sheet1.write_merge(last_row, last_row, 1, 7, _('APPROVED BY'), style_header_foot)
        
        sheet1.write(last_row + 1, 0, name)
        sheet1.write(last_row + 2, 0, position)
        sheet1.write(last_row + 3, 0, date + '  ' + signature)                
        
        sheet1.write_merge(last_row + 1, last_row + 1, 1, 7, name)
        sheet1.write_merge(last_row + 2, last_row + 2, 1, 7, position)
        sheet1.write_merge(last_row + 3, last_row + 3, 1, 7, date + '  '+ signature)
 
        sheet1.protect = True

        return book
