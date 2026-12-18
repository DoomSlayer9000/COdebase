# -*- coding: utf-8 -*-
"""
Created on August, 2013
@author: ann
"""

from osv import osv
from report import report_sxw
from tools.translate import _


class df_finance_report_commons(object):
    """
    Common operations to the reports
    """
    def wrap_word_with_out_spaces(self, word, column_size, separator="\n", fontName="Times-Roman", fontSize=11):
        """ Let that a long word not surpass the width of the column or space in which it shows up.
        :param word: word to wrap
        :param column_size: available size(in points) to show the word
        :param separator: separator when the word is divided
        :param fontName: type of letter
        :param fontSize: size of letter
        :return: (string)processed word with the necessary breaking not to exceed the width of the column
        """
        from reportlab.pdfbase.pdfmetrics import stringWidth

        string_width = stringWidth(word,fontName, fontSize)
        if string_width <= column_size:
            return word
        
        list_to_join = []
        
        def calculate_column(word, column_size, fontName, fontSize):
            list_letters = list(word)
            word_column = ""
            for letter in list_letters:
                word_column += letter
                word_temporal = word
                word = word[1:]
                width_word = stringWidth(word_column,fontName,fontSize)
                if width_word < column_size and not word:
                    list_to_join.append(word_column)
                    break
                if width_word >= column_size:
                    if width_word > column_size:
                        word_column = word_column[:-1]
                        word = word_temporal
                    list_to_join.append(word_column)
                    calculate_column(word, column_size, fontName, fontSize)
                    break 
        calculate_column(word, column_size, fontName, fontSize)
        return separator.join(list_to_join)

    def is_module_install(self, cr, uid, module, context):
        module_obj = self.pool.get('ir.module.module')
        module_id = module_obj.search(cr, uid, [('name', '=', module), ('state', '=', 'installed')],
                                      context=context)
        return module_id
    
    def get_address_company(self, this_company = None):
        address = False
        concat_address = []
        company = self.localcontext['company'] if not this_company else this_company
        company_address = company.partner_id.address
        if company and company_address: 
            if company.street: concat_address.append(_('Street') + ' ' + company.street)
            if company.number: concat_address.append(_('Number') + ' ' + company.number)
            street3 = company.street3 and (' ' + _('y') + ' ' + company.street3) or '' 
            if company.street2: concat_address.append(_('e/') + ' ' + company.street2 + street3)
            if not company.street2: street3
            if company.city: concat_address.append(company.city)
            if company.municipality_id: concat_address.append(company.municipality_id.name)
            if company.state_id: concat_address.append(company.state_id.name)
            if company.country_id: concat_address.append(company.country_id.name)
            address = ", ".join(concat_address)
        return address

    def query_payment_term(self):
        """
        Working with terms if df_treasure is installed.
        Documents such as 'change_letter', 'be_payment' and 'credit_letter' shouldn't 
        appear in the report if they have terms.
        In this case their children if they will have to appear.
        """
        where_payment_term = ''

        # Checking if df_treasure module is installed
        is_install_df_treasure = self.is_module_install(self.cr, self.uid, 'df_treasury', context=self.context)
        if is_install_df_treasure:
            where_payment_term =  """ AND CASE                             
                                          WHEN DOC_TYPE.type in ('change_letter','be_payment')  
                                               AND (SELECT  EFFECT.payment_term  
                                                    FROM df_finance_document, 
                                                         df_treasury_effect EFFECT 
                                                    WHERE df_finance_document.id= DOC.id 
                                                          AND EFFECT.document_id = df_finance_document.id)
                                          THEN FALSE 
                                          WHEN DOC_TYPE.type = 'credit_letter'  
                                               AND (SELECT CREDIT_LETTER.parent_credit_letter_id
                                                    FROM  df_finance_document,
                                                          df_treasury_credit_letter CREDIT_LETTER
                                                    WHERE df_finance_document.id= DOC.id
                                                        AND CREDIT_LETTER.document_id = df_finance_document.id) is NULL
                                         THEN FALSE
                                         ELSE TRUE
                                     END """      
        return where_payment_term
        
    def get_detail_lines(self, doc_ids, analytic_id=None, indicator_id=None):
        """
        :param doc_ids: (string) Financial documents ids with specific syntax ->'(1, 7, 8)'
        :return: dictionary with format like this->{ id_doc1:[{'indicator': X, 'account_analytic': Y, 'amount': Z} ,
         {{'indicator': D, 'account_analytic': F, 'amount': P}} ....], id_doc2: ... }
        """
        doc_lines_by_id = {}
        filter_analytic = ' AND LINE.analytic_id =  %s ' % (analytic_id) if analytic_id else ''
        filter_indicator = ' AND LINE.indicator_id =  %s ' % (indicator_id) if indicator_id else ''
        query_get_lines = """ SELECT DOC.id AS document_id, 
                                      INDICATOR.name AS indicator,
                                      ACCOUNT.name AS account_analytic, 
                                      LINE.amount AS amount
                               FROM  df_finance_document DOC
                               LEFT JOIN      df_finance_document_line LINE 
                                                   ON (LINE.document_id = DOC.id) 
                               LEFT JOIN      df_indicator INDICATOR 
                                                  ON (INDICATOR.id = LINE.indicator_id) 
                               LEFT JOIN      account_analytic_account ACCOUNT 
                                                  ON (ACCOUNT.id = LINE.analytic_id)                              
                               WHERE DOC.id in %s %s %s""" % (doc_ids,filter_indicator,filter_analytic)
        
        self.cr.execute(query_get_lines)                   
        doc_lines = self.cr.dictfetchall()      
        
        for doc_line in doc_lines:
            doc_id = doc_line['document_id']
            del doc_line['document_id']
            if doc_id not in doc_lines_by_id: 
                doc_lines_by_id[doc_id] = list()
            doc_lines_by_id[doc_id].append(doc_line)        
        
        return doc_lines_by_id
        
    def get_accounts_parent_data(self, doc_ids):
        """ Get parent bank accounts details related with financial documents(doc_ids)
        :param doc_ids: (string) Financial documents ids with specific syntax ->'(1, 7, 8)'
        :return: dictionary with format like this->
        {acc_number_parent1: {holder_parent: X},acc_number_parent2: {holder_parent: Y},...}
        """
        account_parent_details = {}
        query_get_account_parent_data = """SELECT (CASE WHEN BANK_ACCOUNT.parent_id is NULL
                                                        THEN BANK_ACCOUNT.acc_number
                                                        ELSE (SELECT B.acc_number
                                                              FROM res_partner_bank B 
                                                              WHERE B.id = BANK_ACCOUNT.parent_id)
                                                    END) AS acc_number_parent, 
                                                   (CASE WHEN BANK_ACCOUNT.parent_id is NULL
                                                        THEN BANK_ACCOUNT.holder
                                                        ELSE (SELECT B.holder
                                                              FROM res_partner_bank B 
                                                              WHERE B.id = BANK_ACCOUNT.parent_id)
                                                    END) AS holder_parent    
                                           FROM df_finance_document DOC
                                           INNER JOIN res_partner_bank BANK_ACCOUNT
                                                     ON (BANK_ACCOUNT.id = DOC.company_bank_account_id)                                   
                                           WHERE DOC.id in %s
                                        """ % (doc_ids)
            
        self.cr.execute(query_get_account_parent_data)
        accounts_parents = self.cr.dictfetchall()
    
        for account_parent in accounts_parents:
            acc_number = account_parent['acc_number_parent']
            del account_parent['acc_number_parent']
            account_parent_details[acc_number] = account_parent   
            
        return account_parent_details 

    def get_accounts_availability_balance(self, account_ids, before_date, analytic_account):
        """ Calculate open balance book of bank accounts by date
        :param account_ids: bank accounts ids
        :param before_date: date
        :param analytic_account: analytic account
        :return: dictionary with format like this: {acc_number1: {initial_availability: X}, {acc_number2:..}...}
        """
        account_available_balance = {}
        if not before_date:  # Get original open_balance_book of bank account
            query = """SELECT BANK_ACCOUNT.acc_number AS acc_number,
                               (CASE WHEN BANK_ACCOUNT.open_balance_book is Null
                                     THEN 0.0
                                     ELSE BANK_ACCOUNT.open_balance_book
                                END ) AS initial_availability
                        FROM   res_partner_bank BANK_ACCOUNT"""
        else:
            if analytic_account:  # Use to calculate credit and debit of financial documents
                query = """SELECT BANK_ACCOUNT.acc_number AS acc_number ,
                                  (BANK_ACCOUNT.open_balance_book + 
                                   SUM( CASE WHEN (CATEG.nature = 'credit' 
                                               AND  HISTORY.state_key not in ('returned','cancelled'))        
                                               OR  (CATEG.nature = 'debit' 
                                               AND HISTORY.state_key in ('returned','cancelled')) 
                                         THEN LINE.amount 
                                         ELSE 0.0
                                       END) -
                                   SUM( CASE WHEN (CATEG.nature = 'debit' 
                                               AND  HISTORY.state_key not in ('returned','cancelled'))        
                                               OR  (CATEG.nature = 'credit' 
                                               AND HISTORY.state_key in ('returned','cancelled')) 
                                         THEN LINE.amount 
                                         ELSE 0.0
                                       END)) AS initial_availability                  
                           FROM res_partner_bank BANK_ACCOUNT  
                           INNER JOIN df_finance_document DOC 
                                 ON (DOC.company_bank_account_id = BANK_ACCOUNT.id)
                           INNER JOIN df_finance_document_category CATEG 
                                 ON (CATEG.id = DOC.type_id)                   
                           LEFT JOIN  df_finance_document_line LINE ON (LINE.document_id = DOC.id) 
                           INNER JOIN df_finance_state_historic HISTORY 
                                 ON (HISTORY.finance_document_id = DOC.id)     
                           WHERE BANK_ACCOUNT.id in %s AND 
                            HISTORY.state_key in ('transit','returned','processed','cancelled','deposited','bank_stack')
                            AND (CASE WHEN HISTORY.state_key = 'bank_stack'
                                                AND  (SELECT  H.state_key 
                                                      FROM df_finance_state_historic H 
                                                      WHERE H.finance_document_id = HISTORY.finance_document_id 
                                                            AND H.state_date <=  HISTORY.state_date
                                                            AND H.id != HISTORY.id 
                                                       ORDER BY state_date DESC LIMIT 1) NOT IN  ('transit','deposited') 
                                            THEN FALSE
                                            ELSE TRUE 
                                      END)
                            AND HISTORY.state_date < '%s'
                          GROUP BY BANK_ACCOUNT.acc_number,
                                   BANK_ACCOUNT.open_balance_book""" % (account_ids, before_date)
            else:  # Use to calculate statement bank account
                query = """ SELECT BANK_ACCOUNT.acc_number,
                           (CASE WHEN EXISTS( SELECT BANK_STATEMENT.id
                                              FROM account_bank_statement BANK_STATEMENT
                                              WHERE BANK_STATEMENT.account_select = BANK_ACCOUNT.id
                                                    AND BANK_STATEMENT.date_statement < '%s') 
                                 THEN (SELECT (CASE WHEN BANK_STATEMENT.ending_balance_book is Null
                                                    THEN 0.0
                                                    ELSE BANK_STATEMENT.ending_balance_book
                                               END) AS ending_balance_book
                                       FROM account_bank_statement BANK_STATEMENT
                                       WHERE BANK_STATEMENT.account_select = BANK_ACCOUNT.id 
                                             AND BANK_STATEMENT.date_statement < '%s'
                                       ORDER BY BANK_STATEMENT.date_statement  LIMIT 1 )  
                    
                                 ELSE (CASE WHEN BANK_ACCOUNT.open_balance_book is Not Null
                                            THEN BANK_ACCOUNT.open_balance_book
                                            ELSE 0.0
                               END)
                             END) +  SUM( CASE WHEN (CATEG.nature = 'credit' 
                                                           AND  HISTORY.state_key not in ('returned','cancelled'))        
                                                           OR  (CATEG.nature = 'debit' 
                                                          AND HISTORY.state_key in ('returned','cancelled')) 
                                                     THEN LINE.amount 
                                                     ELSE 0.0
                                                   END) -
                                               SUM( CASE WHEN (CATEG.nature = 'debit' 
                                                        AND  HISTORY.state_key not in ('returned','cancelled'))        
                                                           OR  (CATEG.nature = 'credit' 
                                                          AND HISTORY.state_key in ('returned','cancelled')) 
                                                     THEN LINE.amount 
                                                     ELSE 0.0
                                                   END) AS initial_availability
                            FROM res_partner_bank BANK_ACCOUNT                 
                            LEFT JOIN df_finance_document DOC 
                                        ON (DOC.company_bank_account_id = BANK_ACCOUNT.id)
                            LEFT JOIN df_finance_document_category CATEG 
                                                     ON (CATEG.id = DOC.type_id)                   
                                               LEFT JOIN  df_finance_document_line LINE ON (LINE.document_id = DOC.id) 
                                               LEFT JOIN df_finance_state_historic HISTORY 
                                                     ON (HISTORY.finance_document_id = DOC.id)     
                                               WHERE 
                                                     BANK_ACCOUNT.id in %s AND 
                                                     (HISTORY.state_key in ('transit','returned','processed','cancelled','deposited','bank_stack')
                                                     OR HISTORY.state_key is Null)
                                                     AND (CASE WHEN HISTORY.state_key = 'bank_stack' 
                                                                    AND  (SELECT  H.state_key 
                                                                          FROM df_finance_state_historic H 
                                                                          WHERE H.finance_document_id = HISTORY.finance_document_id 
                                                                                AND H.state_date <=  HISTORY.state_date
                                                                                AND H.id != HISTORY.id 
                                                                           ORDER BY state_date DESC LIMIT 1) NOT IN  ('transit','deposited') 
                                                                THEN FALSE
                                                                ELSE TRUE 
                                                          END)
                                                    AND (HISTORY.state_date < '%s' OR HISTORY.state_date is Null)
                                                        
                             GROUP BY BANK_ACCOUNT.id""" % (before_date, before_date, account_ids, before_date)

        self.cr.execute(query)
        account_datas = self.cr.dictfetchall()
        
        for a in account_datas:
            acc_number = a['acc_number']
            del a['acc_number'] 
            account_available_balance[acc_number] = a
   
        return account_available_balance
              
    def get_finance_docs_details(self, attributes, doc_ids, add_where=''):
        """ Get financial documents details
        :param attributes: (list) finance documents fields
        :param doc_ids: financial documents ids
        :param add_where: filters to add to original query
        :return: dictionary with format like this: {id_document1: {details..}}
        """
        doc_details_by_id = {}
        query_select = ""
        query_from = ""

        dict_select_fields = {
            'acronym': ('CATEG.acronym AS acronym', 'CATEG'),
            'nature': ('CATEG.nature AS nature', False),
            'code': ('DOC.code AS code', False),
            'emission_date': ('DOC.emission_date AS emission_date', False),
            'process': ("""(SELECT MAX(THIS_HISTORY.state_date)
                            FROM  df_finance_state_historic THIS_HISTORY
                            WHERE THIS_HISTORY.finance_document_id = DOC.id
                                   AND THIS_HISTORY.state_key = DOC.state) AS process""", False),
            'lot': ('DOC.lot AS lot', False),
            'cross_reference': ("""(SELECT array_to_string(array_agg(THIS_CATEG.acronym||'-'||df_finance_document.code) , ', ')
                                    FROM df_finance_document, df_finance_document_category AS THIS_CATEG
                                    WHERE df_finance_document.document_rel_id = DOC.id AND
                                         THIS_CATEG.id = df_finance_document.type_id) AS cross_reference""",False),
            'state': ('DOC.state AS state', False),
            'partner_company': ('PARTNER.name AS partner_company', 'PARTNER')
        }
        
        dict_from = {'CATEG': """ INNER JOIN  df_finance_document_category CATEG 
                                   ON (CATEG.id = DOC.type_id) """,
                     'PARTNER': """ LEFT JOIN res_partner PARTNER
                                   ON (PARTNER.id = DOC.partner_id)"""
        }

        for a in attributes:
            if a in dict_select_fields:
                query_select += ' , ' +  dict_select_fields[a][0]
                get_from = dict_select_fields[a][1]
                if get_from: query_from += ' ' + dict_from[get_from]
                    
        query_template = """ SELECT DOC.id AS document_id  %s 
                             FROM df_finance_document DOC %s 
                             WHERE DOC.id in %s %s  """ %(query_select,query_from,doc_ids,add_where)
        
        self.cr.execute(query_template)
        doc_details = self.cr.dictfetchall()
     
        for doc_detail in doc_details:
                doc_id = doc_detail['document_id']
                del doc_detail['document_id']
                doc_details_by_id[doc_id] = doc_detail        

        return doc_details_by_id

    def get_history_docs_finance(self, add_to_query):
        """ Get financial documents history
        :param add_to_query: filters to add to original query
        :return: (list) [{'history_id': X,'document_id': Y, 'state_key':A, 'acc_number': E, 'acc_number_parent': Z}, {}]
        """
        query = """ SELECT DISTINCT ON (RESULT.document_id,RESULT.state_key_exclude)
                            RESULT.history_id,  
                            RESULT.document_id,
                            RESULT.state_key,
                            RESULT.acc_number,
                            RESULT.acc_number_parent
                     FROM ( SELECT HISTORIC.id AS history_id, 
                                  DOC.id AS document_id,
                                  HISTORIC.state_key AS state_key,
                                  BANK_ACCOUNT.acc_number AS acc_number,
                                  (SELECT B.acc_number 
                                   FROM res_partner_bank B  
                                   WHERE B.id =  BANK_ACCOUNT.parent_id) AS acc_number_parent,
                                   (CASE 
                                          WHEN HISTORIC.state_key in ('returned','expired','cancelled')
                                          THEN 'invert'
                                          ELSE 'no_invert'
                                    END) as state_key_exclude
                            FROM    df_finance_document DOC 
                            INNER JOIN    df_finance_state_historic HISTORIC 
                                 ON (HISTORIC.finance_document_id = DOC.id)
                            INNER JOIN    res_partner_bank BANK_ACCOUNT  
                                 ON (BANK_ACCOUNT.id = DOC.company_bank_account_id) 
                            %s ) RESULT """ % (add_to_query)

        self.cr.execute(query)
        doc_histories = self.cr.dictfetchall()
        return doc_histories
                                      
    def STATUS(self):
        """
        States with states initial letter to show in reports
        """
        status = {'transit': _('T'),
                  'returned': _('R'),
                  'processed': _('P'),
                  'cancelled': _('C'),
                  'deposited': _('D'),
                  'expired': _('E'),
                  'bank_statement': _('T'),
        }
        return status

    def get_user_name(self, pooler = None):
        user_model = self.pool.get('res.users') if not pooler else pooler.get('res.users')    
        user_name = user_model.read(self.cr, self.uid, self.uid, ['name'])['name']
        return user_name
            
    def get_employee_position(self, pooler = None):
        position = ""
        employee_model = self.pool.get('hr.employee') if not pooler else pooler.get('hr.employee')
        employee_id = employee_model.search(self.cr, self.uid, [('user_id', '=', self.uid)])
        if employee_id:
            if employee_model.read(self.cr, self.uid, employee_id[0],
                               ['occupational_cat_id'], context=self.context):
                position = employee_model.read(self.cr, self.uid,
                               employee_id[0], ['occupational_cat_id'],
                               context=self.context)['occupational_cat_id'][1]
        return position

    def get_model_details(self, cr, uid, context, model, instance_ids, list_fields):
        res = {}
        obj = self.pool.get(model)
        models_data = obj.read(cr, uid, instance_ids, list_fields)

        for model_data in models_data:
            id = model_data['id']
            del model_data['id']
            res[id] = model_data

        return res

    def extend_process_bitmap_xlwt(self):
        from xlwt import Bitmap
        def _process_bitmap(bitmap):
            """Convert a 24 bit bitmap into the modified internal format used by Windows.
            This is described in BITMAPCOREHEADER and BITMAPCOREINFO structures in the
            MSDN library.
        
            """
            from struct import pack, unpack
            tp_bmp = type(bitmap) 
            
            if tp_bmp is type("bitmap"):
                # Open file and binmode the data in case the platform needs it.
                fh = file(bitmap, "rb") 
                try: 
                    # Slurp the file into a string.
                    data = fh.read()
                finally: 
                    fh.close()
            else: 
                fh = bitmap
                try: 
                    # Slurp the file into a string.
                    data = fh.getvalue()
                 
                finally: 
                    fh.close()
     
            # Check that the file is big enough to be a bitmap.
            if len(data) <= 0x36:
                raise Exception("bitmap doesn't contain enough data.")
            # The first 2 bytes are used to identify the bitmap.
            if (data[:2] != "BM"):
                raise Exception("bitmap doesn't appear to to be a valid bitmap image.")
            # Remove bitmap data: ID.
            data = data[2:]
            # Read and remove the bitmap size. This is more reliable than reading
            # the data size at offset 0x22.
            #
            size = unpack("<L", data[:4])[0]
            size -=  0x36   # Subtract size of bitmap header.
            size +=  0x0C   # Add size of BIFF header.
            data = data[4:]
            # Remove bitmap data: reserved, offset, header length.
            data = data[12:]
            # Read and remove the bitmap width and height. Verify the sizes.
            width, height = unpack("<LL", data[:8])
            data = data[8:]
            if (width > 0xFFFF):
                raise Exception("bitmap: largest image width supported is 65k.")
            if (height > 0xFFFF):
                raise Exception("bitmap: largest image height supported is 65k.")
            # Read and remove the bitmap planes and bpp data. Verify them.
            planes, bitcount = unpack("<HH", data[:4])
            data = data[4:]
            if (bitcount != 24):
                raise Exception("bitmap isn't a 24bit true color bitmap.")
            if (planes != 1):
                raise Exception("bitmap: only 1 plane supported in bitmap image.")
            # Read and remove the bitmap compression. Verify compression.
            compression = unpack("<L", data[:4])[0]
            data = data[4:]
            if (compression != 0):
                raise Exception("bitmap: compression not supported in bitmap image.")
            # Remove bitmap data: data size, hres, vres, colours, imp. colours.
            data = data[20:]
            # Add the BITMAPCOREHEADER data
            header = pack("<LHHHH", 0x000c, width, height, 0x01, 0x18)
            data = header + data
            return (width, height, size, data)

        setattr(Bitmap, '_process_bitmap', _process_bitmap)
    
