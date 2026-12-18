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
from osv import osv
from osv import fields
from osv import orm
from tools.translate import _
import tools
import decimal_precision as dp
from datetime import datetime
from dateutil.relativedelta import relativedelta
from tools.amount_to_text import *
from tools import amount_to_text_en
from df_amount_to_text_es import *
from df_amount_to_text_en import *
from lxml import etree
from threading import Semaphore


add_amount_to_text_function('es', amount_to_text_es)
amount_to_text_en._translate_funcs.update({'es': amount_to_text_es})
add_amount_to_text_function('en', amount_to_text_enx)
amount_to_text_en._translate_funcs.update({'en': amount_to_text_enx})

from df_finance_commons import DOCUMENT_WITH_TERMS
from df_finance_commons import DOCUMENT_STATUS
from df_finance_commons import DOCUMENT_GROUP
from df_finance_commons import DOCUMENT_TYPES
from df_finance_commons import DOCUMENT_NATURE
from df_finance_commons import STATE_TRANSITION_GROUP

TREASURY_DOCUMENTS = {}
BANC_DOCUMENTS = {}
CASH_DOCUMENTS = {}
FINANCIAL_DOCUMENTS = {}


def register_document_type(kind, document_type, sync_lines=False,
                           references=None, **args):
    """ register a financial document kind, taking into account his type and
        more configuration params
        kind: specify the document's
       kind wich must be cash, bank or treasury"""
    global CASH_DOCUMENTS, TREASURY_DOCUMENTS, BANC_DOCUMENTS,\
            FINANCIAL_DOCUMENTS
    params = {
        'sync_lines': sync_lines,
        'references': references and references or [],
        'desc': args.get('desc', ''),
    }
    for a in args:
        if args[a]:
            params[a] = args[a]
    if kind == 'treasury':
        TREASURY_DOCUMENTS[document_type] = params
    if kind == 'bank':
        BANC_DOCUMENTS[document_type] = params
    if kind == 'cash':
        CASH_DOCUMENTS[document_type] = params
    FINANCIAL_DOCUMENTS[document_type] = params

sync_lines_mutex = Semaphore()  # Semaphore for sync_lines method calls control


class df_finance_document(osv.osv):
    """This is the basic model of financial documents.
       code: type char , help="Code of document",
       emission_date: type date, help="Emission date of document",
       due_date: type date, help="Due date of document",
       delivery_date: type date, help="Delivery date of the document",
       date_of_receipt: type date, help="Date of Receipt of the document",
       reconcile: type boolean, help="Allow Reconciliation?",
       description: type text, help="Description of the document",
       lot: type char, help="Lot of the document",
       state: type selection, help="Document´s state",
       status_bar: type selection,
       type_id: type many2one, help="Category of the document",
       partner_id: type many2one, help="Name of the client / provider to
                                     which you are doing Financial Document",
       company_id: type many2one, help="My company",
       partner_bank_account_id: type many2one, help="Bank account holder
                               belonging to the customer/supplier",
       company_bank_account_id: type many2one, help="My company bank account",
       parent_id: type many2one,
       child_ids: type one2many,
       document_rel_id: type many2one,
       cross_reference_ids: type one2many,
       line_ids: type one2many,
       state_historic_ids: type one2many,
       type: type related,
       acronym: type related,
       date_last_state: type related,
       nature: type related,
       received_by: type reference, help="Person who receives the document",
       delivered_by: type reference, help="Person delivering the document",
       amount: type function, help="Sum of the amounts of all detail lines
                                    of financial document.",
       equivalent_amount: type function, help="Sum of the equivalent amounts
                                    of all detail lines
                                    of financial document.",
       letter_amount: type function, help="Total amount of document written
                                   in characters.",
       equivalent_letter_amount: type function, help="Total equivalent amount
                                   of document written in characters.",
       move_ids: type function,
       journal_id: type function,
       period_id: type function,
       currency_id: type function,
       first_move_date: type date,
       talonary_id: type many2one,
       write_date: type datetime,
       partner_company_id: type integer,
       """
    _name = "df.finance.document"
    _description = "Base Document"
    _rec_name = "type_id"

    def name_get(self, cr, uid, ids, context=None):
        """
        This function name_get: Function that redefine the string
        that is displayed in a field relating to this model.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains the string
        that is displayed in a field relating to this model.
        """
        if context is None:
            context = {}
        var = []
        if isinstance(ids, (int, long)):
            ids = [ids]
        if ids:
            doc = self.browse(cr, uid, ids, context)
            for d in doc:
                cat = self.pool.get('df.finance.document.category').browse(cr,
                                                   uid, d.type_id.id, context)
                if d.code:
                    if cat:
                        for i in range(len(DOCUMENT_TYPES)):
                            if DOCUMENT_TYPES[i][0] == cat.type_id.type:
                                doc_type = _(DOCUMENT_TYPES[i][1])
                                break
                        for i in range(len(DOCUMENT_NATURE)):
                            if DOCUMENT_NATURE[i][0] == cat.nature:
                                cat_nature = _(DOCUMENT_NATURE[i][1])
                                break
                        var.append((d.id, (d.code and \
                                (d.code + ' - ' + cat.name + ' - ' + \
                             doc_type) or '') + ' - ' + cat_nature))
                else:
                    if cat:
                        for i in range(len(DOCUMENT_TYPES)):
                            if DOCUMENT_TYPES[i][0] == cat.type_id.type:
                                doc_type = _(DOCUMENT_TYPES[i][1])
                                break
                        for i in range(len(DOCUMENT_NATURE)):
                            if DOCUMENT_NATURE[i][0] == cat.nature:
                                cat_nature = _(DOCUMENT_NATURE[i][1])
                                break
                        var.append((d.id, (cat.name and \
                                (cat.name + ' - ' + doc_type) or '') \
                                + ' - ' + cat_nature))
        return var

    def default_get(self, cr, uid, fields, context=None):
        """
        This function default_get: Define default values ​​for the types of
        financial documents that can be created in the statement.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: list of field,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary whit the field are modified.
        """
        if context is None:
            context = {}
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        doc_categ_id = context.get('doc_categ_id', None)
        nature = context.get('nature', False)
        res = super(df_finance_document, self).default_get(cr,
                                        uid, fields, context=context)
        if doc_categ_id:
            res['type_id'] = doc_categ_id
        if nature:
            if nature == 'credit':
                res['received_by'] = user._table_name + ',%d'%(user.id)
            elif nature == 'debit':
                res['delivered_by'] = user._table_name + ',%d'%(user.id)
        list_ = []
        for bank in DOCUMENT_GROUP['bank']:
            list_.append(bank)
        list_.append(DOCUMENT_GROUP['treasury'][0])
        list_.append(DOCUMENT_GROUP['treasury'][1])
        list_.append(DOCUMENT_GROUP['cash'][5])
        if 'date_ec' in context and context['date_ec']:
            if 'type' in context and context['type'] in list_:
                res['emission_date'] = context['date_ec']
        if 'account' in context and 'type' in context:
            res['company_bank_account_id'] = context['account']
            if context['type'] != DOCUMENT_GROUP['bank'][3] and \
                            context['type'] != DOCUMENT_GROUP['bank'][4]:
                bank_account_obj = self.pool.get('res.partner.bank').\
                                        browse(cr, uid, context['account'],
                                                           context=context)
                res['partner_id'] = bank_account_obj.bank.partner_id.id
        return res

    def _amount_compute(self, cr, uid, ids, field_name, args, context=None):
        """
        This function _amount_compute: Function that compute the amount of the
        finance document according to each line amount.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param field_name: field name,
        @param args: list of arg,
        @param context: context arguments, like lang, time zone
        @return: Returns the total amount according to each line amount."""
        # language in what the current user has the ui (user interface)
        # can be extracted from the context but we always not have context
        lang = ((self.pool.get('res.users').browse(cr, uid, uid,
                        context=context).context_lang).split('_')[0]).strip()
        # default values for the required documents
        result = dict.fromkeys(ids, {'amount': 0.00, 'letter_amount': '',
                                     'equivalent_amount': 0.00})
        # compute the amount and amount_letter according to his lines
        for document in self.browse(cr, uid, ids, context=context):
            # if the document has line sum the amount of each
            if document.line_ids:
                for line in document.line_ids:
                    result[document.id]['amount'] += line.amount
                    result[document.id]['equivalent_amount'] += \
                                                        line.equivalent_amount
            # obtain the company currency or if present the
            # bank account currency for amount_letter calculation
            # the bank account currency is the same as
            #(related field) the bank account journal
            currency = document.company_id.currency_id
            if document.company_bank_account_id and \
                                document.company_bank_account_id.currency:
                currency = document.company_bank_account_id.currency
            result[document.id]['letter_amount'] = \
                            amount_to_text(result[document.id]['amount'], lang,
                                                    currency.symbol)
            result[document.id]['equivalent_letter_amount'] = \
                    amount_to_text(result[document.id]['equivalent_amount'],
                                   lang, currency.symbol)
        return result

    def _line2doc(self, cr, uid, ids, context=None):
        """
        This function _line2doc: Function that obtain the lines of all
        reference document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains lines associated to
        reference document.
        """
        result = {}
        for line in self.pool.get('df.finance.document.line').browse(cr, uid,
                                                     ids, context=context):
            result[line.document_id.id] = True
        return result.keys()

    def onchange_due_date(self, cr, uid, ids, emission_date, context=None):
        """
        This onchange onchange_due_date: Validate the emission date and compute
        the due date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param emission_date: emission date of the document,
        @param context: context arguments, like lang, time zone
        @return: Returns the due date value and validate the emission date.
        """
        res = {}
        if context is None:
            context = {}
        if emission_date:
            """ If the date of issue of the document is changed so change
             Automatic the date of receipt and the date of delivery"""
            res['date_of_receipt'] = emission_date
            res['delivery_date'] = emission_date
            """the due date is calculated from the lifetime defined
            for this document category. """
            res['due_date'] = None
            today = datetime.strftime(datetime.today(), '%Y-%m-%d')
            if 'compute_due_date' in context and \
                                context['compute_due_date'] == False:
                res['due_date'] = None
                return {'value': res}
            if 'type' in context:
                if context['type'] not in DOCUMENT_WITH_TERMS:
                    if emission_date > today:
                        raise osv.except_osv(_('Error'), _("The emission date "
                                       "cannot be after the actual day."))
                    else:
                        if 'type' in context:
                            if context['type']:
                                var1 = self._get_var(cr, uid, context['type'],
                                                     context=context)
                                if emission_date and var1 >= 0:
                                    due_date = datetime.strptime(emission_date,
                                                        '%Y-%m-%d') + \
                                                relativedelta(days=+var1)
                                    res['due_date'] = due_date.\
                                                        strftime('%Y-%m-%d')
                return {'value': res}

    def _get_var(self, cr, uid, aux, context=None):
        """
        This function _get_var: VHelper method for calculating the due date.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param aux: Assistant variable,
        @param emission_date: emission date of the document,
        @param context: context arguments, like lang, time zone
        @return: Returns the life of the document according her type.
        """
        if context is None:
            context = {}
        var = -1
        type_doc_id = self.pool.get('df.finance.document.type').search(cr, uid,
                                        [('type', '=', aux)], context=context)
        type_doc_obj = self.pool.get('df.finance.document.type').browse(cr,
                                                     uid, type_doc_id,
                                                     context=context)
        if type_doc_obj:
            for type_obj in type_doc_obj:
                if type_obj.life > 0:
                    var = type_obj.life - 1
        return var

    def _function_nature_aux(self, cr, uid, ids, field_name, args,
                             context=None):
        """
        This function _function_nature_aux: Function used for the translation
        of the nature of the financial document..
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns the nature of the document for translate.
        """
        if context is None:
            context = {}
        nature_aux = ''
        result = {}
        if 'nature' in context:
            nature_aux = context['nature']
            for i in range(len(DOCUMENT_NATURE)):
                if DOCUMENT_NATURE[i][0] == nature_aux:
                    nature_aux = _(DOCUMENT_NATURE[i][1])
                    break
            for document in self.browse(cr, uid, ids, context=context):
                result[document.id] = nature_aux
        else:
            for document in self.browse(cr, uid, ids, context=context):
                nature_aux = document.nature
                for i in range(len(DOCUMENT_NATURE)):
                    if DOCUMENT_NATURE[i][0] == nature_aux:
                        nature_aux = _(DOCUMENT_NATURE[i][1])
                        break
                result[document.id] = nature_aux
        return result

    def _get_country_company(self, cr, uid, company_id,
                              context=None):
        """
        This function _get_country_company: Function that obtain
        the company country.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param company_id: company id,
        @param context: context arguments, like lang, time zone
        @return: Returns the company country.
        """
        country = ""
        if context is None:
            context = {}
        if company_id:
            company_obj = self.pool.get('res.company').browse(cr, uid,
                                            company_id, context=context)
            if company_obj.country_id:
                country = company_obj.country_id.name
        return country

    def _get_company_bank_account(self, cr, uid, company_id,
                                  context=None):
        """
        This function _get_company_bank_account: Function that obtain the
        company bank account.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param company_id: company id,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of bank accounts of the company.
        """
        if context is None:
            context = {}
        comp_bank_account_ids = []
        if 'active_model' in context:
            if context['active_model'] == 'df.treasury.schedule.step1':
                return comp_bank_account_ids
        company_obj = self.pool.get('res.company').browse(cr, uid,
                                                          company_id,
                                                          context=context)
        comp_bank_account_ids = self.pool.get('res.partner.bank').\
                    search(cr, uid, [('partner_id', '=',
                                      company_obj.partner_id.id),
                                     ('close_account', '=', False)],
                           context=context)
        return comp_bank_account_ids

    def _get_partner_bank_account(self, cr, uid, partner_id,
                                  context=None):
        """
        This function _get_partner_bank_account: Function that obtain the
        partner bank account.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param company_id: company id,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of bank accounts of the partner.
        """
        if context is None:
            context = {}
        partner_bank_account_ids = self.pool.get('res.partner.bank').\
                    search(cr, uid, [('partner_id', '=', partner_id),
                                     ('close_account', '=', False)],
                           context=context)
        return partner_bank_account_ids

    def _get_category(self, cr, uid, type_categ, nature, context=None):
        """
        This function _get_category: Function that obtain the category of the
        finance document according the document type and nature.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param type_categ: document type,
        @param nature: document nature,
        @param context: context arguments, like lang, time zone
        @return: Returns the category of financial document given
        its type and nature.
        """
        if context is None:
            context = {}
        cat_ids = self.pool.get('df.finance.document.category').search(cr,
                                                                       uid,
                  [('type_id.type', '=', type_categ), ('nature', '=', nature)],
                                                               context=context)
        return cat_ids

    def onchange_company_data(self, cr, uid, ids, company_id,
                              company_bank_account_id, context=None):
        """
        This onchange onchange_company_data: Controls the bank account
        of the company.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param company_id: company id,
        @param company_bank_account_id: company bank account id,
        @param context: context arguments, like lang, time zone
        @return: Returns a company bank account filter.
        """
        res = {}
        domain = []
        if context is None:
            context = {}
        if company_bank_account_id:
                bank_account_obj = self.pool.get('res.partner.bank').browse(cr,
                                                                        uid,
                                                       company_bank_account_id,
                                                           context=context)
                company_obj = self.pool.get('res.company').browse(cr, uid,
                                                                  company_id,
                                                              context=context)
                if bank_account_obj.partner_id.id != company_obj.partner_id.id:
                    res['company_bank_account_id'] = None
        if 'type' in context and 'nature' in context:
            id_list = self._get_category(cr, uid, context['type'],
                                         context['nature'], context=context)
            if len(id_list) == 1:
                res['type_id'] = id_list[0]

        if company_id:
            """Search all bank accounts of the company and
            sets one by default. """
            comp_bank_account_ids = self._get_company_bank_account(cr, uid,
                                                               company_id,
                                                               context=context)
            if context['type'] in DOCUMENT_GROUP['cash'] and\
                                'company_bank_account_invisible' in context:
                if len(comp_bank_account_ids) == 1:
                    res['company_bank_account_id'] = comp_bank_account_ids[0]
            elif context['type'] not in DOCUMENT_GROUP['cash'] and\
                                            len(comp_bank_account_ids) == 1:
                res['company_bank_account_id'] = comp_bank_account_ids[0]
            country = self._get_country_company(cr, uid, company_id,
                                               context=context)
            if country:
                res['company_country'] = country
            obj = self.pool.get('res.company').browse(cr, uid, company_id,
                                                      context=context)
            """If a document is created from a statement by default
            puts the same bank account. """
            if 'account' in context:
                domain = [('|')]
                domain.append(('parent_id', '=', context['account']))
                domain.append(('id', '=', context['account']))
                domain.append(('close_account', '=', False))
                # no debe cargarse aqui.... revisar lo del contexto
                res['company_bank_account_id'] = context['account']
            else:
                domain = [('partner_id', '=', obj.partner_id.id),
                          ('close_account', '=', False)]

        if 'type' in context and 'nature' in context:
            if context['type'] in DOCUMENT_GROUP['treasury'] and \
                                            context['nature'] == 'debit':
                res['invisible_code'] = True
        return {'value': res, 'domain': {'company_bank_account_id': domain}}

    def onchange_partner_data(self, cr, uid, ids, partner_id, company_id,
                              partner_bank_account_id, context=None):
        """
        This onchange onchange_partner_data: Controls the bank account
        of the partner.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param partner_id: partner id,
        @param company_id: company id,
        @param partner_bank_account_id: partner bank account id,
        @param context: context arguments, like lang, time zone
        @return: Returns a partner bank account filter.
        """
        res = {}
        domain = []
        if context is None:
            context = {}
        if partner_bank_account_id:
                bank_account_obj = self.pool.get('res.partner.bank').browse(cr,
                                                                        uid,
                                                       partner_bank_account_id,
                                                           context=context)
                if bank_account_obj.partner_id.id != partner_id:
                    res['partner_bank_account_id'] = None

        if partner_id and company_id:
            domain = [('partner_id', '=', partner_id),
                      ('close_account', '=', False)]
            """Search all bank accounts of the partner and
            sets one by default. """
            partner_bank_account_ids = self._get_partner_bank_account(cr, uid,
                                                               partner_id,
                                                               context=context)
            if len(partner_bank_account_ids) == 1:
                res['partner_bank_account_id'] = partner_bank_account_ids[0]

            if 'nature' in context:
                nature = context['nature']
                partner_obj = self.pool.get('res.partner').browse(cr, uid,
                                                                  partner_id,
                                                              context=context)
                """If a document is created from a statement by default puts
                the bank branch as the partner of the document. """
                if 'account' in context and 'type' in context:
                    if context['type'] == DOCUMENT_GROUP['bank'][1] or \
                                context['type'] == DOCUMENT_GROUP['bank'][2]:
                        bank_account_obj = self.pool.get('res.partner.bank').\
                                        browse(cr, uid, context['account'],
                                                           context=context)
                        res['partner_id'] = bank_account_obj.bank.partner_id.id
                else:
                    if nature == 'debit':
                        if partner_obj.supplier == False:
                            if partner_obj.employee == False:
                                if 'type' in context and context['type'] ==\
                                                DOCUMENT_GROUP['treasury'][0]:
                                    res['partner_id'] = None
                    elif nature == 'credit' and partner_obj.customer == False:
                        res['partner_id'] = None
                if 'pad_r' in context and partner_obj.employee == False and\
                                                            nature == 'debit':
                    res['partner_account'] = True
                else:
                    res['partner_account'] = False
        else:
            domain = [('partner_id', '=', -1)]
        return {'value': res, 'domain': {'partner_bank_account_id': domain}}

    def _setting_talonary_sequence(self, cr, uid, ids, context=None):
        """
        This function _setting_talonary_sequence: Send to execute
        the sequence of book.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Send to execute the sequence of book.
        """
        if context is None:
            context = {}

        document = self.browse(cr, uid, ids[0], context=context)

        talonary_id = self._check_conditions_to_set_checkbook(cr, uid,
                                                             document, context)
        if talonary_id:
            talonary_obj = self.pool.get('df.finance.talonary').browse(cr, uid,
                                                                talonary_id[0])
            next_val = talonary_obj.next_by_id(talonary_id[0], context=context)
            return {'next_val': next_val, 'talonary_id': talonary_id[0]}

    def onchange_code(self, cr, uid, ids, type_id, context=None):
        """
        This onchange onchange_code: Selecting a category of
        document Document Code field with the acronym of the category is full.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param type_id: document type,
        @param context: context arguments, like lang, time zone
        @return: Returns the document code using the acronym of the
        category document.
        """
        res = {}
        if type_id:
            if context['type'] in DOCUMENT_GROUP['bank']:
                category_doc_obj = self.pool. \
                            get('df.finance.document.category').browse(cr,
                                                    uid, type_id,
                                                    context=context)
                res['code'] = category_doc_obj.acronym
        return {'value': res}

    def onchange_test_amount(self, cr, uid, ids, line_ids, context=None):
        """
        This onchange onchange_test_amount: Allows you to control when
        the financial document is edited in a given state the sum of
        the amount of detail lines do not exceed the total amount of
        the document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param line_ids: list of line,
        @param context: context arguments, like lang, time zone
        @return: Returns the ok if the sum of amount line edited is equals
        that amount total before of the change.
        """
        res = {}
        if context is None:
            context = {}
        total = 0
        if ids:
            line_objs = self.browse(cr, uid, ids[0], context=context).line_ids
            if line_objs:
                for obj in line_objs:
                    if line_ids:
                        for line_id in line_ids:
                            if obj.id == line_id[1]:
                                if line_id[2] and 'amount' in line_id[2]:
                                    total += line_id[2]['amount']
                                else:
                                    total += obj.amount
        if line_ids:
            for line_id in line_ids:
                if line_id[1] == False:
                    if line_id[2] and 'amount' in line_id[2]:
                        total += line_id[2]['amount']
                if line_id[2] and 'amount' in line_id[2]:
                    if round(line_id[2]['amount'], 2) <= 0:
                        raise osv.except_osv(_('Error'),
                                     _("The amount of detail lines must be "
                                               "greater than zero."))
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.amount > 0 and obj.amount != total and obj.state != 'draft':
                raise osv.except_osv(_('Error'),
                                     _("The sum of the amounts "
                                               "of detail lines is ") + ' ' +
                                                     str(total) + ' ' +
                                       _(" and has to be equal than the "
                                         "amount of the financial document."))

        res['amount_copy'] = total
        return {'value': res}

    def onchange_test_due_date(self, cr, uid, ids, emission_date, due_date,
                               context=None):
        """
        This onchange onchange_test_due_date: Check that the expiration date
        is not earlier than the date of issuance of the document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns ok if the due date value if more than emission date.
        """
        if emission_date and due_date:
            if emission_date > due_date:
                raise osv.except_osv(_('Error'), _("The due date cannot be "
                                               "before the emission date."))
        return

    def update_context(self, cr, uid, document_category_id, context=None):
        """
        This function update_context: Function that update the context.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param document_category_id: document category id,
        @param context: context arguments, like lang, time zone
        @return: Returns a new context updated.
        """
        var = {}
        document_category_obj = self.pool.get('df.finance.document.category')
        category_obj = document_category_obj.browse(cr, uid,
                                                    document_category_id,
                                                    context=context)
        category_type = category_obj.type_id.type
        category_type_nature = category_obj.nature
        if category_type == 'surcharge':
            var.update({'type': 'surcharge',
                           'nature': 'debit',
                           'bco_i': True,
                           'child_ro': True,
                           'code_r': True,
                           'pc_i': True,
                           'pbaid_i': True,
                           'pid_i': True,
                           'dd_i': True,
                           'la_i': True,
                           'pc_i': True,
                           'cc_i': True,
                           'cbaid_r': True,
                           'paid_r': True,
                           'op_r': 0,
                           'not_adv': True})
        elif category_type == 'banking_commission':
            var.update({'type': 'banking_commission',
                           'nature': 'debit',
                           'bco_i': True,
                           'pc_i': True,
                           'pbaid_i': True,
                           'code_r': True,
                           'dd_i': True,
                           'cids_i': True,
                           'pc_i': True,
                           'cc_i': True,
                           'cr_i': True,
                           'cbaid_r': True,
                           'paid_r': True,
                           'not_adv': True})
        elif category_type == 'adjustment':
            if category_type_nature == 'debit':
                var.update({'type': 'adjustment',
                               'nature': 'debit',
                               'bco_i': True,
                               'pc_i': True,
                               'pbaid_i': True,
                               'code_r': True,
                               'dd_i': True,
                               'cids_i': True,
                               'cc_i': True,
                               'cr_i': True,
                               'cbaid_r': True,
                               'pid_r': True,
                               'paid_r': True,
                               'not_adv': True})
            else:
                var.update({'type': 'adjustment',
                               'nature': 'credit',
                               'bco_i': True,
                               'pc_i': True,
                               'pbaid_i': True,
                               'code_r': True,
                               'dd_i': True,
                               'cids_i': True,
                               'cc_i': True,
                               'cbaid_r': True,
                               'pid_r': True,
                               'cr_i': True,
                               'paid_r': True,
                               'not_adv': True})
        elif category_type == 'automated_payments':
            var.update({'type': 'automated_payments',
                           'nature': 'credit',
                           'bco_i': True,
                           'code_r': True,
                           'dd_i': True,
                           'cids_i': True,
                           'pc_i': True,
                           'cc_i': True,
                           'cr_i': True,
                           'pid_r': True,
                           'cbaid_r': True,
                           'paid_r': True,
                           'adv_i': True,
                           'not_adv': True})
        elif category_type == 'automated_charges':
            var.update({'type': 'automated_charges',
                           'nature': 'debit',
                           'bco_i': True,
                           'code_r': True,
                           'dd_i': True,
                           'cids_i': True,
                           'pc_i': True,
                           'cc_i': True,
                           'cr_i': True,
                           'pid_r': True,
                           'cbaid_r': True,
                           'paid_r': True,
                           'not_adv': True})
        elif category_type == 'check':
                var.update({'type': 'check',
                            'cc_i': True,
                            'code_r': True \
                                if category_type_nature == 'credit' else False,
                            'pc_i': True})
        elif category_type == 'liquidity_letter':
                var.update({'type': 'liquidity_letter',
                             'cbaid_r': True,
                             'paid_r': True,
                             'pad_r': True})
        elif category_type == 'transfer':
                var.update({'type': 'transfer'})
        elif category_type == 'change_letter':
                var.update({'type': 'change_letter'})
        elif category_type == 'check_deposit':
            var.update({'company_bank_account_invisible': 0,
                        'ab_i': 1,
                        'ad_i': 1,
                        'check_income_receipt_invisible': 0,
                        'fund_type': ['deposit', 'mixed'],
                        'fund_state': 'constituted',
                        'nature': 'credit',
                        'type': 'ckeck_deposit',
                        'dda_i': 0,
                        'bank_slip_invisible': 0,
                        'dd_r': 0})
        elif category_type == 'cash_deposit':
            var.update({'company_bank_account_invisible': 0,
                        'ab_i': 1,
                        'ad_i': 1,
                        'cash_income_receipt_invisible': 0,
                        'fund_type': ['deposit', 'mixed'],
                        'fund_state': 'constituted',
                        'nature': 'credit',
                        'type': 'cash_deposit',
                        'dda_i': 0,
                        'bank_slip_invisible': 0,
                        'dd_r': 0})
        return var

    def _category_domain(self, cr, uid, type_doc, context=None):
        """
        This function _category_domain: Function that Stable category list
        for some types of documents that have only one nature.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param type_doc: document type,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains the name get of all
        document category according whit type_doc and nature=credit.
        """
        if context is None:
            context = {}
        type_ids = []
        if type_doc:
            cat_ids = self.pool.get('df.finance.document.category').\
                            search(cr, uid, [('type_id.type', '=', type_doc),
                                             ('nature', '=', 'debit')],
                                       context=context)
            cat_obj = self.pool.get('df.finance.document.category').\
                                      browse(cr, uid, cat_ids, context=context)
            if cat_obj:
                for obj in cat_obj:
                    type_ids.extend(obj.name_get(context=context))
        return type_ids

    def _partner_domain(self, cr, uid, nature, context=None):
        """
        This function name_get: Function that Filters the list of partner
        selected according to the nature of the document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param nature: document nature,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains the partner name get according
        the document nature.
        """
        if context is None:
            context = {}
        partner_ids = []
        if nature:
            _ids = []
            if nature == 'credit':
                _ids = self.pool.get('res.partner').search(cr, uid,
                                                  [('customer', '=', True)],
                                                  context=context)
            elif nature == 'debit':
                _ids = self.pool.get('res.partner').search(cr, uid,
                                                  [('supplier', '=', True)],
                                                  context=context)
            partner_obj = self.pool.get('res.partner').browse(cr, uid, _ids,
                                                              context=context)
            if partner_obj:
                for obj in partner_obj:
                    partner_ids.extend(obj.name_get(context=context))
        return partner_ids

    def _get_type_for_view(self, cr, uid, type_doc, context=None):
        """
        This function _get_type_for_view: Function that obtain the string
        of the tree view type according the type_doc.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param type_doc: document type,
        @param context: context arguments, like lang, time zone
        @return: Returns the string of the tree view type according
        the type_doc.
        """
        for i in range(len(DOCUMENT_TYPES)):
            if DOCUMENT_TYPES[i][0] == type_doc:
                type_ = _(DOCUMENT_TYPES[i][1])
                break
        if 'view_type' in context:
            if context['view_type'] == 'form':
                return type_
            else:
                if type_doc == 'check':
                    return _('Checks')
                elif type_doc == 'transfer':
                    return _('Transfers')
                elif type_doc == 'liquidity_letter':
                    return _('Liquidity letters')
                elif type_doc == 'onat_model':
                    return _('ONAT Models')
        return type_

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function that:
            1- Search form is checked to show according to the
                document type.
            2- Redefine the string to display in the bank account
                of the company field.
            3- Redefine the string to display in the field of
                financial document category.
            4- Filter list to show partner.
            5- Redefine the list of states in a document
                according to their nature.
            6- Redefine the string to display the name of the
                partner field according to their nature.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view id,
        @param view_type: view type,
        @param context: context arguments, like lang, time zone
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return:
            1- Search form is checked to show according to the
                document type.
            2- Redefine the string to display in the bank account
                of the company field.
            3- Redefine the string to display in the field of
                financial document category.
            4- Filter list to show partner.
            5- Redefine the list of states in a document
                according to their nature.
            6- Redefine the string to display the name of the
                partner field according to their nature.
        """
        if context is None:
            context = {}
        view_pool = self.pool.get('ir.ui.view')
        if view_type == 'search':
            flag = False
            if 'type' not in context and 'bank' not in context and \
                                                    'child_ro' not in context:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.general.search')], limit=1,
                                            context=context)
                flag = True
            elif 'cash' in context and context['cash'] == True:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.general.search')], limit=1,
                                            context=context)
                flag = True

            if flag:
                if view_ids:
                    res = super(df_finance_document, self).\
                                                fields_view_get(cr, user,
                                                        view_ids[0], view_type,
                                                        context,
                                                        toolbar=toolbar,
                                                        submenu=submenu)
                    user_obj = self.pool.get('res.users').browse(cr, user,
                                                         user, context=context)
                    list_ids = self.pool.get('res.partner.bank').search(cr,
                                        user, [('partner_id', '=',
                                        user_obj.company_id.partner_id.id)],
                                        context=context)
                    res['fields']['company_bank_account_id']['selection'] = \
                                self.pool.get('res.partner.bank').name_get(cr,
                                                               user, list_ids,
                                                               context=context)
                    pool = self.pool.get('df.finance.document.category')
                    type_ids = pool.search(cr, user, [('type', 'in',
                                               DOCUMENT_GROUP['treasury'])],
                                           context=context)
                    res['fields']['type_id']['selection'] = pool.name_get(cr,
                                                              user, type_ids,
                                                              context=context)
                    if 'nature' in context:
                        nature = context['nature']
                        list_partner = self._partner_domain(cr, user,
                                                            nature,
                                                           context=context)
                        res['fields']['partner_id']['selection'] = list_partner
                        pool_module = self.pool.get('ir.module.module')
                        module = 'df_bank'
                        module_ids = pool_module.search(cr, user,
                                                        [('name', '=', module),
                                                         ('state', 'in',
                                                            ['installed'])])
                        if context['nature'] == 'credit':
                            list_state = [
                            ('draft', _('Draft')),
                            ('pend_depos', _('Pending to Deposit')),
                            ('transit', _('Transit')),
                            ('returned', _('Returned')),
                            ('processed', _('Processed')),
                            ('expired', _('Expired')),
                            ('cancelled', _('Cancelled')),
                            ('confirmed', _('Confirmed')),
                            ('deposited', _('Deposited'))
                            ]
                        elif context['nature'] == 'debit':
                            list_state = [
                            ('draft', _('Draft')),
                            ('pend_signature', _('Pending of Signature')),
                            ('transit', _('Transit')),
                            ('returned', _('Returned')),
                            ('processed', _('Processed')),
                            ('annulled', _('Annulled')),
                            ('expired', _('Expired')),
                            ('cancelled', _('Cancelled')),
                            ('pending', _('Pending'))
                            ]
                        else:
                            list_state = []
                        if module_ids:
                            list_state.append(('bank_statement',
                                               _('From Bank')))
                        res['fields']['state']['selection'] = list_state
                        doc = etree.XML(res['arch'])
                        flag1 = False
                        if 'type' in context and context['type'] in \
                                                    DOCUMENT_GROUP['treasury']:
                            flag1 = True
                        elif 'type' not in context:
                            flag1 = True
                        if flag1:
                            nature = context['nature']
                            partner_string = ''
                            if nature == 'debit':
                                partner_string = _('Supplier')
                            elif nature == 'credit':
                                partner_string = _('Customer')
                            nodes = doc.xpath("//field[@name='partner_id']")
                            for node in nodes:
                                node.set('string', partner_string)
                                orm.setup_modifiers(node, None,
                                                    context=context,
                                                    in_tree_view=False)
                            res['arch'] = etree.tostring(doc)
#                    Para el nombre del buscar
                    doc = etree.XML(res['arch'])
                    type_doc = context.get('type', False)
                    if type_doc and type_doc != ' ':
                        context['view_type'] = 'search'
                        type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                        doc.attrib['string'] = type_
                    res['arch'] = etree.tostring(doc)
            elif 'type' in context and context['type'] == 'surcharge':
                    view_ids = view_pool.search(cr, user, [('name', '=',
                                  'surchage.document.search')], limit=1,
                                            context=context)
                    if view_ids:
                        res = super(df_finance_document, self).\
                                                    fields_view_get(cr, user,
                                                        view_ids[0], view_type,
                                                            context,
                                                            toolbar=toolbar,
                                                            submenu=submenu)
#                        Para el nombre del buscar
                        doc = etree.XML(res['arch'])
                        type_doc = context.get('type', False)
                        if type_doc:
                            context['view_type'] = 'search'
                            type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                            doc.attrib['string'] = type_
                        res['arch'] = etree.tostring(doc)
                        user_obj = self.pool.get('res.users').browse(cr, user,
                                                         user, context=context)

                        list_ids = self.pool.get('res.partner.bank').search(cr,
                                        user, [('partner_id', '=',
                                        user_obj.company_id.partner_id.id)],
                                        context=context)
                        res['fields']['company_bank_account_id']['selection'] = \
                                self.pool.get('res.partner.bank').name_get(cr,
                                                               user, list_ids,
                                                               context=context)
            else:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.search')], limit=1,
                                            context=context)
                if view_ids:
                    res = super(df_finance_document, self).\
                                                fields_view_get(cr, user,
                                                        view_ids[0], view_type,
                                                        context,
                                                        toolbar=toolbar,
                                                        submenu=submenu)
                    user_obj = self.pool.get('res.users').browse(cr, user,
                                                         user, context=context)
                    list_ids = self.pool.get('res.partner.bank').search(cr,
                                        user, [('partner_id', '=',
                                        user_obj.company_id.partner_id.id)],
                                        context=context)
                    res['fields']['company_bank_account_id']['selection'] = \
                                self.pool.get('res.partner.bank').name_get(cr,
                                                               user, list_ids,
                                                               context=context)
                    if 'bank' in context and context['bank'] == True:
                        list_state = [
                                      ('deposited', _('Deposited')),
                                      ('confirmed', _('Confirmed')),
                                      ('transit', _('Transit')),
                                      ('pending', _('Pending')),
                                      ('processed', _('Processed')),
                                      ('returned', _('Returned')),
                                    ]
                        doc = etree.XML(res['arch'])
                        nodes = \
                         doc.xpath("//field[@name='company_bank_account_id']")
                        for node in nodes:
                            node.set('invisible', "True")
                            orm.setup_modifiers(node, None,
                                                context=context,
                                                in_tree_view=False)
                        res['arch'] = etree.tostring(doc)
                    else:
                        list_state = self._status_bar(cr, user,
                                                      context=context)
                        doc = etree.XML(res['arch'])
                        if 'type' in context and context['type'] in \
                                               DOCUMENT_GROUP['treasury'] and \
                                               'nature' in context:
                            nature = context['nature']
                            list_partner = self._partner_domain(cr, user,
                                                                nature,
                                                               context=context)
                            res['fields']['partner_id']['selection'] =\
                                                                list_partner
                            partner_string = ''
                            if nature == 'debit':
                                partner_string = _('Supplier')
                            elif nature == 'credit':
                                partner_string = _('Customer')
                            nodes = doc.xpath("//field[@name='partner_id']")
                            for node in nodes:
                                node.set('string', partner_string)
                                orm.setup_modifiers(node, None,
                                                    context=context,
                                                    in_tree_view=False)
                            res['arch'] = etree.tostring(doc)
                    res['fields']['state']['selection'] = list_state
                    if 'surcharge' in context and context['surcharge']:
                        cat_ids = []
                        list_doc_in_surcharge = ['check', 'transfer',
                                                 'credit_letter']
                        for cat in list_doc_in_surcharge:
                            cat_ids.extend(self._category_domain(cr, user, cat,
                                                            context=context))
                        res['fields']['type_id']['selection'] = cat_ids
                    elif 'type' in context:
                        cat_ids = self._category_domain(cr, user,
                                                        context['type'],
                                                        context=context)
                        res['fields']['type_id']['selection'] = cat_ids
#                   Para el nombre del buscar
                    doc = etree.XML(res['arch'])
                    type_doc = context.get('type', False)
                    if type_doc:
                        context['view_type'] = 'search'
                        type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                        doc.attrib['string'] = type_
                    res['arch'] = etree.tostring(doc)
        elif view_type == 'tree':
            flag = False
            if 'type' not in context and 'child_ro' not in context:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.general.tree')], limit=1,
                                            context=context)
                flag = True
            elif 'bank' in context and context['bank']:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.general.tree')], limit=1,
                                            context=context)
                flag = True
            elif 'cash' in context and context['cash'] == True:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.general.tree')], limit=1,
                                            context=context)
                flag = True

            if flag:
                if view_ids:
                    res = super(df_finance_document, self).\
                                                fields_view_get(cr, user,
                                                        view_ids[0], view_type,
                                                        context,
                                                        toolbar=toolbar,
                                                        submenu=submenu)
                    if 'nature' in context:
                        doc = etree.XML(res['arch'])
                        nature = context['nature']
                        partner_string = ''
                        if nature == 'debit':
                            partner_string = _('Supplier')
                        elif nature == 'credit':
                            partner_string = _('Customer')
                        nodes = doc.xpath("//field[@name='partner_id']")
                        for node in nodes:
                            node.set('string', partner_string)
                            orm.setup_modifiers(node, None,
                                                context=context,
                                                        in_tree_view=False)
                        res['arch'] = etree.tostring(doc)
#                   Para el nombre del listar
                    doc = etree.XML(res['arch'])
                    type_doc = context.get('type', False)
                    if type_doc:
                        context['view_type'] = 'tree'
                        type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                        doc.attrib['string'] = type_
                    res['arch'] = etree.tostring(doc)
            elif 'type' in context and context['type'] == 'surcharge':
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'surchage.document.tree')], limit=1,
                                            context=context)
                if view_ids:
                    res = super(df_finance_document, self).\
                                                fields_view_get(cr, user,
                                                    view_ids[0], view_type,
                                                        context,
                                                        toolbar=toolbar,
                                                        submenu=submenu)
                    doc = etree.XML(res['arch'])
                    type_doc = context.get('type', False)
                    if type_doc and type_doc != ' ':
                        context['view_type'] = 'tree'
                        type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                        doc.attrib['string'] = type_
                    res['arch'] = etree.tostring(doc)
            else:
                view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.tree')], limit=1,
                                            context=context)
                if view_ids:
                    res = super(df_finance_document, self).\
                                                fields_view_get(cr, user,
                                                        view_ids[0], view_type,
                                                        context,
                                                        toolbar=toolbar,
                                                        submenu=submenu)
                    if 'pi_i' in context:
                        doc = etree.XML(res['arch'])
                        nodes = doc.xpath("//field[@name='parent_id']")
                        for node in nodes:
                            node.set('string', _('Income receipt'))
                            orm.setup_modifiers(node, None, context=context,
                                                        in_tree_view=False)
                        res['arch'] = etree.tostring(doc)
                    if 'type' in context and 'nature' in context:
                        doc = etree.XML(res['arch'])
                        if context['type'] in DOCUMENT_GROUP['treasury']:
                            nature = context['nature']
                            partner_string = ''
                            if nature == 'debit':
                                partner_string = _('Supplier')
                            elif nature == 'credit':
                                partner_string = _('Customer')
                            nodes = doc.xpath("//field[@name='partner_id']")
                            for node in nodes:
                                node.set('string', partner_string)
                                orm.setup_modifiers(node, None,
                                        context=context, in_tree_view=False)
                            res['arch'] = etree.tostring(doc)
#                   Para el nombre del listar
                    doc = etree.XML(res['arch'])
                    type_doc = context.get('type', False)
                    if type_doc and type_doc != ' ':
                        context['view_type'] = 'tree'
                        type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                        doc.attrib['string'] = type_
                    res['arch'] = etree.tostring(doc)
        elif view_type == 'form':
            flag2 = False
            if 'doc_categ_id' in context and context['doc_categ_id']:
                new_context = self.update_context(cr, user,
                                                  context['doc_categ_id'],
                                                  context)
                context.update(new_context)
                if 'type' in context and context['type'] == 'surcharge':
                    view_ids = view_pool.search(cr, user, [('name', '=',
                                  'surchage.document.form')], limit=1,
                                            context=context)
                    if view_ids:
                        res = super(df_finance_document, self).\
                                            fields_view_get(cr, user,
                                                    view_ids[0], view_type,
                                                    context,
                                                    toolbar=toolbar,
                                                    submenu=submenu)
                        flag2 = True
                        domain = []
                        if 'type' in context and \
                                                context['type'] == 'surcharge':
                            domain.append(('type', '=', 'surcharge'))
                            res['fields']['type_id']['domain'] = domain
#                       Para el nombre del formulario
                        doc = etree.XML(res['arch'])
                        type_doc = context.get('type', False)
                        if type_doc:
                            context['view_type'] = 'form'
                            type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                            doc.attrib['string'] = type_
                        res['arch'] = etree.tostring(doc)
                else:
                    view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.form')], limit=1,
                                            context=context)
                    if view_ids:
                        res = super(df_finance_document, self).\
                                            fields_view_get(cr, user,
                                                    view_ids[0], view_type,
                                                    context,
                                                    toolbar=toolbar,
                                                    submenu=submenu)
                        flag2 = True
#                       Para el nombre del formulario
                        doc = etree.XML(res['arch'])
                        type_doc = context.get('type', False)
                        if type_doc:
                            context['view_type'] = 'form'
                            type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                            doc.attrib['string'] = type_
                        res['arch'] = etree.tostring(doc)
            else:
                if 'type' in context and context['type'] == 'surcharge':
                    view_ids = view_pool.search(cr, user, [('name', '=',
                                  'surchage.document.form')], limit=1,
                                            context=context)
                    if view_ids:
                        res = super(df_finance_document, self).\
                                            fields_view_get(cr, user,
                                                    view_ids[0], view_type,
                                                    context,
                                                    toolbar=toolbar,
                                                    submenu=submenu)
                        flag2 = True
#                       Para el nombre del formulario
                        doc = etree.XML(res['arch'])
                        type_doc = context.get('type', False)
                        if type_doc:
                            context['view_type'] = 'form'
                            type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                            doc.attrib['string'] = type_
                        res['arch'] = etree.tostring(doc)
                else:
                    view_ids = view_pool.search(cr, user, [('name', '=',
                                  'finance.document.form')], limit=1,
                                            context=context)
                    if view_ids:
                        res = super(df_finance_document, self).\
                                            fields_view_get(cr, user,
                                                    view_ids[0], view_type,
                                                    context,
                                                    toolbar=toolbar,
                                                    submenu=submenu)
                        flag2 = True
#                       Para el nombre del formulario
                        doc = etree.XML(res['arch'])
                        type_doc = context.get('type', False)
                        if type_doc:
                            context['view_type'] = 'form'
                            type_ = self._get_type_for_view(cr, user, type_doc,
                                                        context)
                            doc.attrib['string'] = type_
                        res['arch'] = etree.tostring(doc)
            if flag2:
                if 'type' in context and 'nature' in context:
                    doc = etree.XML(res['arch'])
                    dic_ = {}
                    if 'company_bank_account_id' in context:
                        dic_['company_bank_account_id'] =\
                                            context['company_bank_account_id']
                    if 'active_id' in context:
                        dic_['active_id'] = context['active_id']
                    if 'partner_id' in context:
                        dic_['partner_id'] = context['partner_id']
                    user_obj = self.pool.get('res.users').browse(cr, user,
                                                         user, context=context)
                    account = False
                    if 'account' in context:
                        account = True
                        account_obj = self.pool.get('res.partner.bank').\
                                           browse(cr, user, context['account'],
                                                               context=context)
                        domain_account = ['|',
                                           ('id', '=', context['account']),
                                           ('parent_id', '=',
                                                        context['account'])]
                        res['fields']['company_bank_account_id']['domain'] = \
                                                                domain_account
                        if context['type'] == DOCUMENT_GROUP['bank'][1] or \
                                context['type'] == DOCUMENT_GROUP['bank'][2]:
                            nodes = doc.xpath("//field[@name='company_bank_account_id']")
                            for node in nodes:
                                node.set('readonly', "True")
                                orm.setup_modifiers(node, None,
                                                    context=context,
                                                        in_tree_view=False)
                            nodes = doc.xpath("//field[@name='partner_id']")
                            for node in nodes:
                                node.set('readonly', "True")
                                orm.setup_modifiers(node, None,
                                                    context=context,
                                                        in_tree_view=False)
                            res['arch'] = etree.tostring(doc)

                    if context['type'] == DOCUMENT_GROUP['bank'][1] or \
                                context['type'] == DOCUMENT_GROUP['bank'][2]:
                        domain_partner = [('id', '<>',
                                           user_obj.company_id.partner_id.id)]
                        if account:
                            domain_partner.append(('|'))
                            domain_partner.append(('id', '=',
                                               account_obj.bank.partner_id.id))
                        if context['nature'] == 'credit':
                            domain_partner.append(('customer', '=', True))
                        elif context['nature'] == 'debit':
                            domain_partner.append(('supplier', '=', True))
                        res['fields']['partner_id']['domain'] = domain_partner
                    else:
                        domain_partner = [('id', '<>',
                                           user_obj.company_id.partner_id.id)]
                        if context['nature'] == 'credit':
                            domain_partner.append(('customer', '=', True))
                        elif context['nature'] == 'debit':
                            if context['type'] == \
                                                DOCUMENT_GROUP['treasury'][0]:
                                domain_partner.append(('|'))
                                domain_partner.append(('employee', '=', True))
                            domain_partner.append(('supplier', '=', True))
                        res['fields']['partner_id']['domain'] = domain_partner

                    if context['type'] in DOCUMENT_GROUP['treasury'] or \
                                    context['type'] in DOCUMENT_GROUP['bank']:
                        nature = context['nature']
                        partner_string = _('Partner information')
                        if nature == 'debit':
                            partner_string = _('Supplier information')
                        elif nature == 'credit':
                            partner_string = _('Customer information')
                        seps = doc.\
                           xpath("///separator[@string='Partner information']")
                        for sep in seps:
                            sep.set('string', partner_string)
                        res['arch'] = etree.tostring(doc)

                    if context['type'] in DOCUMENT_GROUP['treasury'] and \
                                                context['nature'] == 'credit':
                        nodes = doc.xpath("//field[@name='code']")
                        for node in nodes:
                            node.set('required', "True")
                            orm.setup_modifiers(node, None, context=context,
                                        in_tree_view=False)
                            res['arch'] = etree.tostring(doc)
                    elif context['type'] in DOCUMENT_GROUP['bank']:
                        nodes = doc.xpath("//field[@name='code']")
                        for node in nodes:
                            node.set('required', "True")
                            orm.setup_modifiers(node, None, context=context,
                                        in_tree_view=False)
                            res['arch'] = etree.tostring(doc)
        return res

    def fields_get(self, cr, uid, fields=None, context=None):
        """
        This function fields_get: Function that According to the nature
        and state of document patterns of behavior for the
        form fields are set.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: list of field,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of fields modified according the nature and
        state of document.
        """
        res = super(df_finance_document, self).fields_get(cr, uid,
                                                 fields, context)
        temp = {}
        article = {}
        if context is None:
            context = {}
        if context:
            if 'nature' in context:
                if context['nature'] == 'credit':
                    article = {
                                'cancelled': [('readonly', True)],
                                'pend_depos': [('readonly', True)],
                                'transit': [('readonly', True)],
                                'expired': [('readonly', True)],
                                'processed': [('readonly', True)],
                                'deposited': [('readonly', True)],
                                'confirmed': [('readonly', True)],
                                'bank_statement': [('readonly', True)],
                                'returned': [('readonly', True)],
                            }
                    temp = article.copy()
                    temp['processed'] = [('readonly', False)]
                elif context['nature'] == 'debit':
                    article = {
                                'cancelled': [('readonly', True)],
                                'transit': [('readonly', True)],
                                'expired': [('readonly', True)],
                                'pend_signature': [('readonly', False)],
                                'annulled': [('readonly', True)],
                                'processed': [('readonly', True)],
                                'confirmed': [('readonly', True)],
                                'bank_statement': [('readonly', True)],
                                'returned': [('readonly', True)],
                            }
                    temp = article.copy()
                    temp['processed'] = [('readonly', False)]
                states = {
                            'code': article,
                            'due_date': article,
                            'emission_date': article,
                            'delivery_date': article,
                            'date_of_receipt': article,
                            'reconcile': article,
                            'lot': article,
                            'type_id': article,
                            'partner_id': article,
                            'partner_bank_account_id': article,
                            'company_bank_account_id': article,
                            'parent_id': article,
                            'line_ids': temp,
                            'message_ids': article,
                            'received_by': article,
                            'delivered_by': article,
#                            'advanced': article,
                        }
                for field in res:
                    if field in states.keys():
                        for key, value in states[field].items():
                            res[field].setdefault('states', {})
                            res[field]['states'][key] = value
                if 'type' in context:
                    article1 = {
                                'domain': [('nature', '=', 'credit')],
                            }
                    states1 = {
                            'type_id': article1,
                        }
                    for field in res:
                        if field in states1.keys():
                            for key, value in states1[field].items():
                                res[field].setdefault('domain', {})
                                res[field]['domain'] = value
        return res

    def _status_bar(self, cr, user, context=None):
        """
        This function _status_bar: Function that redefine the status bar.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns the status bar modified.
        """
        if context is None:
            context = {}
        res = [
                ('draft', _('Draft')),
                ('processed',  _('Processed')),
                ('returned',  _('Returned'))
                ]
        pool_module = self.pool.get('ir.module.module')
        module = 'df_bank'
        module_ids = pool_module.search(cr, user, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
        """If the bank module is installed"""
        if module_ids:
            res.insert(1, ('bank_statement', _('From Bank')))
        return res

    def _get_terms_in_state(self, cr, uid, ids, state, context=None):
        """
        This function _get_terms_in_state: Function that obtains the tems
        of the finance document using the state.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param state: document state,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains the tems of the finance document.
        """
        if context is None:
            context = {}
        list_ids = self.search(cr, uid, [('parent_id', '=', ids),
                                         ('state', '=', state)],
                               order='id ASC', context=context)
        return list_ids

    def _check_type_in_group(self, cr, uid, ids, type_doc, context=None):
        """
        This function _check_type_in_group: Function for obtain
        the module that a given document belongs to its kind.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param type_doc: document type,
        @param context: context arguments, like lang, time zone
        @return: Returns the module that a given document belongs to its kind.
        """
        module = ''
        if type_doc in DOCUMENT_GROUP['bank']:
            module = _('bank')
        elif type_doc in DOCUMENT_GROUP['cash']:
            module = _('cash')
        else:
            module = _('treasury')
        return module

    def _check_income_receipt(self, cr, uid, doc_id, context=None):
        """
        This function _check_income_receipt: Function that
        allows redefinition in the box module and allows
        the posting of the documents involved in a stage.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that allows redefinition in the box module
        and allows the posting of the documents involved in a stage.
        """
        result = {'cash_account': '',
                  'bank_account': '',
                  'cash_account_creditor': False,
                  'bank_account_creditor': False}
        return result

    def _check_in_cash(self, cr, uid, doc_id, old_state, new_state,
                       context=None):
        """
        This function name_get: Function that redefine the string
        that is displayed in a field relating to this model.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param old_state: old state,
        @param new_state: new state,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that allows redefinition in the box module
        and allows the posting of the documents involved in a stage.
        """
        result = {'account_for_lines': '',
                  'bank_account': '',
                  'account_for_lines_creditor': False,
                  'bank_account_creditor': False}
        return result

    def _case1(self, cr, uid, doc_id, old_state, new_state, context=None):
        """
        This function _case1: Function that enables to select the accounts
        to be posting a document according to their nature and status.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param old_state: old state,
        @param new_state: new state,
        @param context: context arguments, like lang, time zone
        @return: Returns a dics that contain the account to be posting a
        document according to their nature and status.
        """
        if context is None:
            context = {}
        if doc_id:
#           data
            doc_obj = self.browse(cr, uid, doc_id, context=context)
            type_doc = doc_obj.type
            internal_transfer = doc_obj.internal_transfer \
                        if type_doc == DOCUMENT_GROUP['treasury'][1] else False
            nature = doc_obj.nature
            partner = doc_obj.partner_id
            account_for_lines = ''
            bank_account = ''
            account_for_lines_creditor = False
            bank_account_creditor = False
            operation = False

            if nature == 'credit':
                if type_doc == DOCUMENT_GROUP['treasury'][0]:
                    flag = False
                    if new_state == 'pend_depos' and old_state == 'reviewed':
                        flag = True
                    elif new_state == 'reviewed' and old_state == 'pend_depos':
                        flag = True
                    elif new_state == 'expired' or new_state == 'cancel' and \
                                                    old_state == 'pend_depos':
                        flag = True
                    if flag:
                        return self._check_in_cash(cr, uid, doc_id, old_state,
                                            new_state, context=context)
                    elif new_state == 'deposited' and \
                                                    old_state == 'pend_depos':
                        if doc_obj.parent_id.type == 'check_income_receipt':
                            return self._check_income_receipt(cr, uid, doc_id,
                                                       context=context)
                        else:
#                            if advanced:
#                                account_for_lines = partner.\
#                                    property_account_anticipate_receivable.id
#                                account_for_lines_creditor = False
#                                bank_account = \
#                                doc_obj.company_bank_account_id.journal_id.\
#                                                  default_debit_account_id.id
#                                bank_account_creditor = True
#                            else:
                            account_for_lines = \
                                        partner.property_account_receivable.id
                            account_for_lines_creditor = False
                            bank_account = \
                               doc_obj.company_bank_account_id.journal_id.\
                                               default_debit_account_id.id
                            bank_account_creditor = True
                    elif new_state == 'returned':
                        if  old_state == 'processed' or old_state == \
                                                            'bank_statement_r':
#                            if advanced:
#                                account_for_lines = \
#                                 partner.\
#                                    property_account_anticipate_receivable.id
#                                account_for_lines_creditor = True
#                            else:
                            account_for_lines = \
                                        partner.property_account_receivable.id
                            account_for_lines_creditor = True
                            bank_account = \
                                   doc_obj.company_bank_account_id.journal_id.\
                                                   default_credit_account_id.id
                            bank_account_creditor = False
                    elif new_state == 'processed' or new_state == \
                                                'bank_statement_r' or\
                                                new_state == 'bank_statement':
                        if old_state == 'returned':
#                            if advanced:
#                                account_for_lines = \
#                                partner.\
#                                    property_account_anticipate_receivable.id
#                                account_for_lines_creditor = False
#                            else:
                            account_for_lines = \
                                         partner.property_account_receivable.id
                            account_for_lines_creditor = False
                            bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                    default_debit_account_id.id
                            bank_account_creditor = True
                elif type_doc == DOCUMENT_GROUP['treasury'][1]:
                    flag1 = False
                    if new_state == 'processed':
                        if old_state in ['bank_statement', 'returned',
                                         'confirmed']:
#                            if advanced:
#                                account_for_lines = partner.\
#                                    property_account_anticipate_receivable.id
#                                account_for_lines_creditor = False
#                            else:
                            if internal_transfer:
                                account_for_lines = \
                                 partner.property_account_various_receivable.id
                            else:
                                account_for_lines = \
                                        partner.property_account_receivable.id
                            account_for_lines_creditor = False
                            bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                default_debit_account_id.id
                            bank_account_creditor = True

                    elif new_state == 'bank_statement' and \
                                                    old_state == 'processed':
#                        if advanced:
#                            account_for_lines = partner.\
#                                property_account_anticipate_receivable.id
#                            account_for_lines_creditor = True
#                        else:
                        if internal_transfer:
                            account_for_lines = \
                                 partner.property_account_various_receivable.id
                        else:
                            account_for_lines = \
                                        partner.property_account_receivable.id
                        account_for_lines_creditor = True
                        bank_account = \
                            doc_obj.company_bank_account_id.journal_id.\
                                            default_debit_account_id.id
                        bank_account_creditor = False

                    elif new_state == 'returned' and old_state == \
                                                                'processed':
                        flag1 = True
                    elif new_state == 'confirmed' and old_state == 'processed':
                        flag1 = True

                    if flag1:
#                        if advanced:
#                            account_for_lines = partner.\
#                                property_account_anticipate_receivable.id
#                            account_for_lines_creditor = True
#                        else:
                        if internal_transfer:
                            account_for_lines = \
                                 partner.property_account_various_receivable.id
                        else:
                            account_for_lines = \
                                        partner.property_account_receivable.id
                        account_for_lines_creditor = True
                        bank_account = \
                                    doc_obj.company_bank_account_id.\
                                    journal_id.default_credit_account_id.id
                        bank_account_creditor = False

            elif nature == 'debit':
                flag2 = False
                flag3 = False
                if new_state == 'transit' and old_state == 'pend_signature':
                    flag2 = True
                elif new_state == 'processed' or \
                                            new_state == 'bank_statement_r':
                    if old_state == 'returned':
                        flag2 = True
                if flag2:
#                    if advanced:
#                        if type_doc == DOCUMENT_GROUP['treasury'][0] and \
#                                                            partner.employee:
#                            operation = True
#                            account_for_lines_creditor = True
#                        else:
#                            account_for_lines = \
#                                partner.property_account_anticipate_payable.id
#                            account_for_lines_creditor = True
#                        bank_account = \
#                                doc_obj.company_bank_account_id.journal_id.\
#                                                default_credit_account_id.id
#                        bank_account_creditor = False
#                    else:
                    if type_doc in [DOCUMENT_GROUP['treasury'][0],
                                    DOCUMENT_GROUP['treasury'][1]]:
                        if partner.employee:
                            operation = True
                        if internal_transfer:
                            account_for_lines = \
                                    partner.property_account_various_payable.id
                        else:
                            account_for_lines = partner.\
                                                    property_account_payable.id
                        bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                default_credit_account_id.id
                    elif type_doc == DOCUMENT_GROUP['treasury'][4]:
                        operation = True
                        bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                default_credit_account_id.id
                    account_for_lines_creditor = True
                    bank_account_creditor = False

                elif new_state == 'cancelled' or new_state == 'expired':
                    if old_state == 'transit':
                        flag3 = True
                elif new_state == 'returned':
                    if old_state == 'processed' or \
                                                old_state == 'bank_statement':
                        flag3 = True
                if flag3:
#                    if advanced:
#                        if type_doc == DOCUMENT_GROUP['treasury'][0] and \
#                                                            partner.employee:
#                            operation = True
#                            account_for_lines_creditor = False
#                        else:
#                            account_for_lines = \
#                                partner.property_account_anticipate_payable.id
#                            account_for_lines_creditor = False
#                        bank_account = \
#                                doc_obj.company_bank_account_id.journal_id.\
#                                                default_debit_account_id.id
#                        bank_account_creditor = True
#                    else:
                    if type_doc in [DOCUMENT_GROUP['treasury'][0],
                                    DOCUMENT_GROUP['treasury'][1]]:
                        if partner.employee:
                            operation = True
                        if internal_transfer:
                            account_for_lines = \
                                    partner.property_account_various_payable.id
                        else:
                            account_for_lines = partner.\
                                                    property_account_payable.id
                        bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                default_debit_account_id.id
                    elif type_doc == DOCUMENT_GROUP['treasury'][4]:
                        operation = True
                        bank_account = \
                                doc_obj.company_bank_account_id.journal_id.\
                                                default_debit_account_id.id
                    account_for_lines_creditor = False
                    bank_account_creditor = True
        if account_for_lines == '' and bank_account == '' and \
            operation == False:
            return False
        result = {'account_for_lines': account_for_lines,
                  'bank_account': bank_account,
                  'account_for_lines_creditor': account_for_lines_creditor,
                  'bank_account_creditor': bank_account_creditor,
                  'operation': operation}
        return result

    def _case2(self, cr, uid, doc_id, old_state, new_state, context=None):
        """
        This function _case1: Function that enables to select the accounts
        to be posting a document according to their nature and status.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param old_state: old state,
        @param new_state: new state,
        @param context: context arguments, like lang, time zone
        @return: Returns a dics that contain the account to be posting a
        document according to their nature and status.
        """
        if context is None:
            context = {}
        if doc_id:
#           data
            doc_obj = self.browse(cr, uid, doc_id, context=context)
            type_doc = doc_obj.type
            nature = doc_obj.nature
            partner = doc_obj.partner_id
            account_for_lines = ''
            bank_account = ''
            account_for_lines_creditor = False
            bank_account_creditor = False
            operation = False

            if new_state == 'processed':
                if old_state == 'bank_statement' or old_state == 'returned':
                    if type_doc in DOCUMENT_GROUP['bank'] and \
                                        type_doc != DOCUMENT_GROUP['bank'][3]:
                        operation = True
                        if nature == 'credit':
                            account_for_lines_creditor = False
                            bank_account = doc_obj.company_bank_account_id.\
                                        journal_id.default_debit_account_id.id
                            bank_account_creditor = True
                        elif nature == 'debit':
                            account_for_lines_creditor = True
                            bank_account = doc_obj.company_bank_account_id.\
                                        journal_id.default_credit_account_id.id
                            bank_account_creditor = False
                    elif type_doc == DOCUMENT_GROUP['bank'][3]:
                        account_for_lines = \
                                        partner.property_account_receivable.id
                        account_for_lines_creditor = False
                        bank_account = doc_obj.company_bank_account_id.\
                                        journal_id.default_debit_account_id.id
                        bank_account_creditor = True

            elif new_state == 'confirmed' or new_state == 'returned':
                if old_state == 'processed':
                    if type_doc in DOCUMENT_GROUP['bank'] and \
                                        type_doc != DOCUMENT_GROUP['bank'][3]:
                        operation = True
                        if nature == 'credit':
                            account_for_lines_creditor = True
                            bank_account = doc_obj.company_bank_account_id.\
                                        journal_id.default_credit_account_id.id
                            bank_account_creditor = False
                        elif nature == 'debit':
                            account_for_lines_creditor = False
                            bank_account = doc_obj.company_bank_account_id.\
                                        journal_id.default_debit_account_id.id
                            bank_account_creditor = True
                    elif type_doc == DOCUMENT_GROUP['bank'][3]:
                        account_for_lines = \
                                        partner.property_account_receivable.id
                        account_for_lines_creditor = True
                        bank_account = doc_obj.company_bank_account_id.\
                                        journal_id.default_credit_account_id.id
                        bank_account_creditor = False

            elif new_state == 'bank_statement' and old_state == 'processed':
                if type_doc in DOCUMENT_GROUP['bank'] and \
                                    type_doc != DOCUMENT_GROUP['bank'][3]:
                    operation = True
                    if nature == 'credit':
                        account_for_lines_creditor = True
                        bank_account = doc_obj.company_bank_account_id.\
                                    journal_id.default_debit_account_id.id
                        bank_account_creditor = False
                    elif nature == 'debit':
                        account_for_lines_creditor = False
                        bank_account = doc_obj.company_bank_account_id.\
                                    journal_id.default_credit_account_id.id
                        bank_account_creditor = True
                elif type_doc == DOCUMENT_GROUP['bank'][3]:
                    account_for_lines = \
                                    partner.property_account_receivable.id
                    account_for_lines_creditor = True
                    bank_account = doc_obj.company_bank_account_id.\
                                    journal_id.default_debit_account_id.id
                    bank_account_creditor = False
        if account_for_lines == '' and bank_account == '' and \
            operation == False:
            return False
        result = {'account_for_lines': account_for_lines,
                  'bank_account': bank_account,
                  'account_for_lines_creditor': account_for_lines_creditor,
                  'bank_account_creditor': bank_account_creditor,
                  'operation': operation}
        return result

    def _account_select(self, cr, uid, doc_id, old_state, new_state,
                        context=None):
        """
        This function _case1: Function that obtain the movement lines
        to be seated in the prepared accounting.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param old_state: old state,
        @param new_state: new state,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contain movement lines that are
        to be seated in the prepared accounting.
        """
        if context is None:
            context = {}
        if doc_id and old_state and new_state:
            doc_obj = self.browse(cr, uid, doc_id, context=context)
            type_doc = doc_obj.type
            nature_doc = doc_obj.nature
            partner = doc_obj.partner_id
            data = {}
            move_data_lines = []
            #      case 1
            if type_doc == DOCUMENT_GROUP['treasury'][0] or \
                                type_doc == DOCUMENT_GROUP['treasury'][1] or \
                                    type_doc == DOCUMENT_GROUP['treasury'][4]:
                data = self._case1(cr, uid, doc_id, old_state, new_state,
                            context=context)
            #      case 2
            elif type_doc in DOCUMENT_GROUP['bank']:
                data = self._case2(cr, uid, doc_id, old_state, new_state,
                            context=context)

            if not data:
                return move_data_lines
            # If there comes the account partner or the operation or the
            # cash on hand
            if 'bank_account' in data and data['bank_account']:
                if 'cash_account' not in data and 'operation' in data and \
                                            data['operation'] == False and \
                                                not data['account_for_lines']:
                    raise osv.except_osv(_("Error!"), _("You must define the "
                                                        "partner account."))
                elif 'cash_account' in data and not data['cash_account']:
                    raise osv.except_osv(_("Error!"), _("You must define the "
                                                            "cash account."))
            else:
                raise osv.except_osv(_("Error!"), _("You must define the "
                                                            "bank account."))

            if 'bank_account' in data and data['bank_account']:
                move_line = {}
                move_line['name'] = doc_obj.code or '/'
                if data['bank_account_creditor']:
                    move_line['credit'] = 0.00
                    move_line['debit'] = doc_obj.amount
                else:
                    move_line['debit'] = 0.00
                    move_line['credit'] = doc_obj.amount
                move_line['account_id'] = data['bank_account']
                if partner:
                    move_line['partner_id'] = partner.id
                move_line['date_maturity'] = doc_obj.due_date
                move_data_lines.append(move_line)

            if 'cash_account' in data and data['cash_account']:
                move_line = {}
                move_line['name'] = doc_obj.code or '/'
                if data['cash_account_creditor']:
                    move_line['credit'] = 0.00
                    move_line['debit'] = doc_obj.amount
                else:
                    move_line['debit'] = 0.00
                    move_line['credit'] = doc_obj.amount
                move_line['account_id'] = data['cash_account']
                if partner:
                    move_line['partner_id'] = partner.id
                move_line['date_maturity'] = doc_obj.due_date
                move_data_lines.append(move_line)

            if 'operation' in data or 'account_for_lines' in data:
                if data['operation'] or data['account_for_lines']:
                    for line in doc_obj.line_ids:
                        move_line = {}
                        move_line['name'] = doc_obj.code or '/'
                        if data['account_for_lines_creditor']:
                            move_line['credit'] = 0.00
                            move_line['debit'] = line.amount
                        else:
                            move_line['debit'] = 0.00
                            move_line['credit'] = line.amount
                        if data['operation'] == True:
                            if line.concept_id.property_account_id:
                                move_line['account_id'] = line.concept_id.\
                                                        property_account_id.id
                            elif type_doc == DOCUMENT_GROUP['bank'][2]:
                                return []
                            else:
                                raise osv.except_osv(_("Error!"),
                                                     _("You must define the "
                                                       "operation account."))
                        elif data['account_for_lines']:
                            if line.advanced:
                                if nature_doc == 'credit':
                                    if partner.\
                                     property_account_anticipate_receivable.id:
                                        move_line['account_id'] = \
                                            partner.property_account_anticipate_receivable.id
                                    else:
                                        raise osv.except_osv(_("Error!"),
                                             _("You must define the "
                                               "partner anticipate receivable "
                                               "account."))
                                elif nature_doc == 'debit':
                                    if partner.\
                                        property_account_anticipate_payable.id:
                                        move_line['account_id'] = \
                                            partner.property_account_anticipate_payable.id
                                    else:
                                        raise osv.except_osv(_("Error!"),
                                             _("You must define the "
                                               "partner anticipate payable "
                                               "account."))
                            else:
                                move_line['account_id'] = \
                                                    data['account_for_lines']
                        if partner:
                            move_line['partner_id'] = partner.id
                        move_line['date_maturity'] = doc_obj.due_date
                        move_line['analytic_account_id'] = line.analytic_id.id
                        move_line['indicator_id'] = line.indicator_id.id
                        move_data_lines.append(move_line)

        return move_data_lines

    def _get_journal(self, cr, uid, ids, field_name, arg, context=None):
        """
        This function _get_journal: Function that obtain the
        journal of a document.
            If a document is obtained cash through the fund.
            If it is a bank document obtained through the bank account.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param field_name: field name,
        @param arg: list of arg,
        @param context: context arguments, like lang, time zone
        @return: Returns the journal of a document.
            If a document is obtained cash through the fund.
            If it is a bank document obtained through the bank account.
        """
        result = {}
        for document in self.browse(cr, uid, ids, context=context):
            if document.type in DOCUMENT_GROUP['cash']:
                journal_id = document.fund_type_id.journal_id.id
            else:
                journal_id = document.company_bank_account_id.journal_id.id
            result[document.id] = journal_id
        return result

    def _get_period_doc(self, cr, uid, ids, field_name, arg, context=None):
        """
        This function _get_period_doc: Function that obtain the
        the period as the emission date of the document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param field_name: field name,
        @param arg: list of arg,
        @param context: context arguments, like lang, time zone
        @return: Returns the period as the emission date of the document.
        """
        result = {}
        for document in self.browse(cr, uid, ids, context=context):
            period_id = self._get_period(cr, uid, document.emission_date,
                                         context)
            result[document.id] = period_id
        return result

    def _get_currency(self, cr, uid, ids, field_name, arg, context=None):
        """
        This function _get_currency: Function that obtain the
        document currency as the bank account associated.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param field_name: field name,
        @param arg: list of arg,
        @param context: context arguments, like lang, time zone
        @return: Returns the document currency as the bank account associated.
        """
        result = {}
        if context is None:
            context = {}
        list1 = ['check', 'change_letter', 'onat_model']
        list2 = ['transfer', 'credit_letter', 'be_payment']
        for document in self.browse(cr, uid, ids, context=context):
            result[document.id] = document.company_bank_account_id.currency.id
            if document.type in list1:
                if document.nature == 'credit':
                    result[document.id] = \
                                document.partner_bank_account_id.currency.id
            elif document.type in list2:
                if document.nature == 'debit':
                    result[document.id] = \
                                document.partner_bank_account_id.currency.id
        return result

    def _check_period(self, cr, uid, ids, date_, context=None):
        """
        This function _check_period: Function that checks if
        the period is open.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param date_: date,
        @param context: context arguments, like lang, time zone
        @return: Returns ok if the period is open.
        """
        if context is None:
            context = {}
        period_id = self._get_period(cr, uid, date_, context=context)
        if period_id:
            periods_obj = self.pool.get('account.period').browse(cr, uid,
                                                                 period_id,
                                                             context=context)
            if periods_obj.state == 'draft':
                return True
            else:
                return False
        return False

    def _get_period(self, cr, uid, date, context=None):
        """
        This function _get_period_doc: Auxiliary function that is used for
        obtain the period using the date param.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param date: date,
        @param context: context arguments, like lang, time zone
        @return: Returns the period as the emission date of the document.
        """
        if context is None:
            context = {}
        periods = self.pool.get('account.period').find(cr, uid, date,
                                                            context=context)
        if periods:
            for period in self.pool.get('account.period').browse(cr, uid,
                                                     periods, context=context):
                if period.date_start != period.date_stop:
                    return period.id
        return False

    def _get_move_data(self, cr, uid, ids, name=None, args=None, context=None):
        """
        This function _get_move_data: Function that gets all
        the movements generated by a document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param name: name,
        @param args: list of arg,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of all the movements generated by a document.
        """
        res = {}
        if context is None:
            context = {}

        for doc in self.browse(cr, uid, ids, context=context):
            move_ids = []
            if doc.child_ids and doc.type in STATE_TRANSITION_GROUP['group2']:
                for child in doc.child_ids:
                    child_move_ids = self._get_document_account_moves(cr, uid,
                                                             child.id, context)
                    if child_move_ids:
                        move_ids.extend(child_move_ids)
            else:
                move_ids = self._get_document_account_moves(cr, uid, doc.id,
                                                            context)
            res[doc.id] = move_ids
        return res

    def _get_document_account_moves(self, cr, uid, doc_id, context=None):
        """
        This function _get_document_account_moves: Function that gets all
        the movements associated with a status of a historical of the
        each document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains all the movements associated
        with a status of a historical of the each document.
        """
        if context is None:
            context = {}
        state_hist_pool = self.pool.get('df.finance.state.historic')
        state_hist_ids = state_hist_pool.search(cr, uid,
                                     [('finance_document_id.id', '=', doc_id),
                                      ('move_id', '!=', None)])
        move_ids = []
        for state_hist in state_hist_pool.browse(cr, uid, state_hist_ids,
                                          context=context):
            move_ids.append(state_hist.move_id.id)
        return move_ids

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        """
        This function _hidden_button_form: Function that hidden buttons
        transitions document according to where it is located and modules
        that are installed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param field: field,
        @param arg: list of arg,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains Hidden buttons transitions
        document according to where it is located and modules
        that are installed.
        """
        res = {}
        result = {}
        if context is None:
            context = {}
        flag = False
        if 'account' in context and 'date_ec' in context:
            flag = True
        pool_module = self.pool.get('ir.module.module')
        module_bank = 'df_bank'
        module_cash = 'df_cash'
        module_bank_ids = pool_module.search(cr, uid,
                                              [('name', '=', module_bank),
                                               ('state', 'in', ['installed'])])
        module_cash_ids = pool_module.search(cr, uid,
                                              [('name', '=', module_cash),
                                               ('state', 'in', ['installed'])])
        states = {'hide_btn_reviewed': True, 'hide_btn_pend_depos': True,
                  'hide_btn_transit': True, 'hide_btn_processed': True,
                  'hide_btn_annulled': True, 'hide_btn_expired': True,
                  'hide_btn_cancelled': True, 'hide_btn_confirmed': True,
                  'hide_btn_pending': True, 'hide_btn_deposited': True,
                  'hide_btn_returned': True, 'hide_btn_pend_signature': True,
                  }
        documents = self.browse(cr, uid, ids)
        for document in documents:
            state_from = document.state
            type_doc = document.type
            nature_doc = document.nature
            result = states.copy()
            #If no are installed the bank module
            if not module_bank_ids:
                if state_from in ['processed']:
                    result['hide_btn_returned'] = False
                elif state_from in ['returned']:
                    result['hide_btn_processed'] = False
            #Check of credit
            if type_doc == 'check' and nature_doc == 'credit':
                if state_from in ['draft']:
                    #If are installed the cash module
                    if module_cash_ids and not flag:
                        result['hide_btn_reviewed'] = False
                        result['hide_btn_cancelled'] = False
                        result['hide_btn_expired'] = False
                    else:
                        result['hide_btn_pend_depos'] = False
                elif state_from in ['reviewed'] and not flag:
                    result['hide_btn_pend_depos'] = False
                    if module_cash_ids:
                        result['hide_btn_cancelled'] = False
                        result['hide_btn_expired'] = False
                elif state_from in ['pend_depos'] and not flag:
                    result['hide_btn_deposited'] = False
                    result['hide_btn_expired'] = False
                    result['hide_btn_cancelled'] = False
                    if module_cash_ids:
                        result['hide_btn_cancelled'] = False
                        result['hide_btn_expired'] = False
                elif state_from in ['deposited']:
                    #If no are installed the bank module
                    if not module_bank_ids:
                        result['hide_btn_processed'] = False
            elif type_doc in ['check', 'transfer', 'onat_model',
                            'liquidity_letter'] and nature_doc == 'debit':
                # Debit
                if state_from in ['draft'] and not flag:
                    result['hide_btn_pend_signature'] = False
                elif state_from in ['pend_signature'] and not flag:
                    result['hide_btn_transit'] = False
                    result['hide_btn_annulled'] = False
                elif state_from in ['transit'] and not flag:
                    result['hide_btn_expired'] = False
                    result['hide_btn_cancelled'] = False
                    #If no are installed the bank module
                    if not module_bank_ids:
                        result['hide_btn_processed'] = False
            elif type_doc in ['transfer', 'liquidity_letter'] and \
                 nature_doc == 'credit':
                # Credit
                if state_from in ['draft']:
                    result['hide_btn_confirmed'] = False
                elif state_from in ['confirmed'] and not flag:
                    result['hide_btn_cancelled'] = False
                    #If no are installed the bank module
                    if not module_bank_ids:
                        result['hide_btn_processed'] = False
            elif type_doc in DOCUMENT_GROUP['bank']:
                if state_from in ['draft']:
                    result['hide_btn_confirmed'] = False
            res[document.id] = result

        return res

    def _get_operation(self, cr, uid, context=None):
        """
        This function _get_operation: Function that defines
        whether the operation field is displayed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains defines whether the operation
        field is displayed.
        """
        if context is None:
            context = {}
        if 'type' in context:
            return context['type'] == 'onat_model' or \
                                    context['type'] in DOCUMENT_GROUP['bank']
        return False

    def _get_advanced(self, cr, uid, context=None):
        """
        This function _get_advanced: Function that defines
        whether the advanced field is displayed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contains defines whether the advanced
        field is displayed.
        """
        if context is None:
            context = {}
        module_ = ['df_payment_order_purchase',
                   'df_payment_order_sale',
                   'df_payment_order_invoice']
        pool_module = self.pool.get('ir.module.module')
        module_ids = pool_module.search(cr, uid, [('name', 'in', module_),
                                                  ('state', 'in',
                                                            ['installed'])])
        list_ = ['be_payment', 'change_letter', 'credit_letter',
                 'liquidity_letter', 'onat_model']
        if module_ids or 'type' in context and context['type'] in list_:
                return False
        return True

    _columns = {
                'invisible_code':
                    fields.boolean('Code Invisible', store=False,
                                   invisible=True),
                'have_operation':
                    fields.boolean('Have Operation'),
                'have_advanced':
                    fields.boolean('Have Advanced'),
                'readonly_code':
                    fields.boolean('Code Readonly', store=False,
                                   invisible=True),
                'partner_account':
                    fields.boolean('Partner account', store=False,
                                   invisible=True),
                'code':
                    fields.char('Code', size=64, help="Code of document"),
                'today_date':
                    fields.date('Today', invisible=True, store=False),
                'emission_date':
                    fields.date('Emission', required=True,
                                help="Emission date of document"),
                'due_date':
                    fields.date('Due', help="Due date of document"),
                'partner_country':
                    fields.char('Partner Country', size=64, readonly=True,
                                domain="[('company_country', '=', \
                                        partner_country)]",
                                        help="Country of the partner"),
                'company_country':
                    fields.char('Company Country', size=64, readonly=True,
                                help="Country of the company"),
                'delivery_date':
                    fields.date('Delivery Date',
                                help="Delivery date of the document"),
                'date_of_receipt':
                    fields.date('Date of Receipt',
                                help="Date of Receipt of the document"),
                'reconcile':
                    fields.boolean('Allow Reconciliation',
                                   help="Allow Reconciliation?"),
                'description':
                    fields.text('Notes', help="Description of the document"),
                'lot':
                    fields.char('Lot', size=64, help="Lot of the document"),
                'state':
                    fields.selection(DOCUMENT_STATUS, 'state', readonly=True,
                                     help="Document´s state"),
                'status_bar':
                    fields.selection(_status_bar, 'Status Bar'),
                'type_id':
                    fields.many2one('df.finance.document.category',
                                    'Category document',
                                    required=True,
                                    help="Category of the document"),
                'partner_id':
                    fields.many2one('res.partner', 'Partner',
                                    help="Name of the client / provider to "
                                    "which you are doing Financial Document"),
                'company_id':
                    fields.many2one('res.company', 'Company', required=True,
                                    help="My company"),
                'partner_bank_account_id':
                    fields.many2one('res.partner.bank',
                                    'Partner Bank account',
                                    help="Bank account holder belonging to "
                                                    "the customer/supplier"),
                'company_bank_account_id':
                    fields.many2one('res.partner.bank',
                                    'Company Bank account',
                                    help="My company bank account"),
                'parent_id':
                    fields.many2one('df.finance.document', 'Parent'),
                'child_ids':
                    fields.one2many('df.finance.document', 'parent_id',
                                    'Reference documents'),
                'document_rel_id':
                    fields.many2one('df.finance.document',
                                    'Document relation'),
                'cross_reference_ids':
                    fields.one2many('df.finance.document', 'document_rel_id',
                                    'Cross-reference'),
                'line_ids':
                    fields.one2many('df.finance.document.line', 'document_id',
                                    'Lines', ondelete='cascade'),
                'state_historic_ids':
                    fields.one2many('df.finance.state.historic',
                                    'finance_document_id',
                                    'State Historic', required=False,
                                    readonly=True, ondelete='cascade'),
                'type':
                    fields.related('type_id', 'type_id', 'type',
                                   type='char', string='type', invisible=True),
                'acronym':
                    fields.related('type_id', 'acronym', type='char',
                                   string='Acronym', store=True),
                'date_last_state':
                    fields.related('state_historic_ids', 'state_date',
                                   type='char', string='Date last state',
                                   invisible=True),
                'nature':
                    fields.related('type_id', 'nature', type='char',
                                   string='Nature', invisible=True),
                'received_by':
                    fields.reference('Received by',
                                     [
                                      ('res.users', 'User'),
                                      ('res.partner.address',
                                       'Contact')],
                                     size=128,
                                     help="Person who receives the document"),
                'delivered_by':
                    fields.reference('Delivered by',
                                     [
                                      ('res.users', 'User'),
                                      ('res.partner.address',
                                       'Contact')], size=128,
                                     help="Person delivering the document"),
                'amount':
                    fields.function(_amount_compute, string='Amount',
                                    digits_compute=dp.get_precision('Account'),
                                    type='float',
                                    multi='amount_compute',
                                    store={
                                           'df.finance.document':
                                                (lambda s, c, u, i,
                                                        ctx=None: i,
                                                        ['child_ids',
                                                         'line_ids'], 20),
                                           'df.finance.document.line':
                                                (_line2doc, ['amount'], 10),
                                                },
                                    method=True,
                               help="Sum of the amounts of all detail lines "
                                    "of financial document."),
                'equivalent_amount':
                    fields.function(_amount_compute,
                            string='Equivalent Amount',
                            digits_compute=dp.get_precision('Account'),
                            type='float', multi='amount_compute',
                            store={
                                   'df.finance.document':
                                        (lambda s, c, u, i,
                                                ctx=None: i,
                                                ['child_ids',
                                                 'line_ids'], 20),
                                   'df.finance.document.line':
                                        (_line2doc, ['equivalent_amount'], 10),
                                        },
                            method=True,
                               help="Sum of the equivalent amounts of all "
                                    "detail lines of financial document."),
                'amount_copy':
                    fields.float('Temporal Amount', invisible=True),
                'nature_aux':
                    fields.function(_function_nature_aux, method=True,
                                    type='char', string='Nature',
                                    store=False),
                'letter_amount':
                    fields.function(_amount_compute, string='Letter Amount',
                                    type='text', size=255,
                                    multi='amount_compute',
                                    store={
                                           'df.finance.document':
                                                (lambda s, c, u, i,
                                                        ctx=None: i,
                                                        ['child_ids',
                                                         'line_ids'], 20),
                                           'df.finance.document.line':
                                                (_line2doc, ['amount'], 10),
                                                },
                                    method=True,
                       help='Total amount of document written in characters.'),
                'equivalent_letter_amount':
                    fields.function(_amount_compute,
                            string='Equivalent Letter Amount',
                            type='text', size=255, multi='amount_compute',
                            store={
                                   'df.finance.document':
                                        (lambda s, c, u, i,
                                                ctx=None: i,
                                                ['child_ids',
                                                 'line_ids'], 20),
                                   'df.finance.document.line':
                                        (_line2doc, ['equivalent_amount'], 10),
                                        },
                            method=True, help="Total equivalent  amount of "
                                            "document written in characters."),

                #Attribute needs for accounting
                'move_ids':
                    fields.function(_get_move_data, string='Account Entry',
                                    type='one2many', relation="account.move"),
                'journal_id':
                    fields.function(_get_journal, type='many2one',
                                               relation='account.journal',
                                               string='Journal', store=True),
                'period_id':
                    fields.function(_get_period_doc, type='many2one',
                                               relation='account.period',
                                               string='Period', store=True),
                'currency_id':
                    fields.function(_get_currency, type='many2one',
                                               relation='res.currency',
                                               string='Currency', store=True),
                #The date of the first accounting
                'first_move_date':
                    fields.date('Date', invisible=True),
                'talonary_id': fields.many2one('df.finance.talonary',
                                              'Talonary', required=False),
                'hide_btn_reviewed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button reviewed', multi="show_btn_form"),
                'hide_btn_pend_depos':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button pend_depos', multi="show_btn_form"),
                'hide_btn_transit':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button transit', multi="show_btn_form"),
                'hide_btn_processed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button processed', multi="show_btn_form"),
                'hide_btn_annulled':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button annulled', multi="show_btn_form"),
                'hide_btn_expired':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button expired', multi="show_btn_form"),
                'hide_btn_cancelled':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button reviewed', multi="show_btn_form"),
                'hide_btn_confirmed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button confirmed', multi="show_btn_form"),
                'hide_btn_pending':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button pending', multi="show_btn_form"),
                'hide_btn_deposited':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button reviewed', multi="show_btn_form"),
                'hide_btn_returned':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button returned', multi="show_btn_form"),
                'hide_btn_pend_signature':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hide button pend_signature',
                      multi="show_btn_form"),
                'write_date':
                    fields.datetime('Update Date', readonly=True),
                'partner_company_id':
                    fields.integer('Partner company', store=False,
                                   invisible=True),
    }

    def _set_partner_company_id(self, cr, uid, context=None):
        """
        This function _set_partner_company_id: Function that obtain the partner
        associated to the company.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone
        @return: Returns the partner associated to the company.
        """
        user_obj = self.pool.get('res.users').browse(cr, uid, uid,
                                                     context=context)
        return user_obj.company_id.partner_id.id

    _defaults = {
                'state': lambda self, cr, uid, context: 'draft',
                'status_bar': lambda self, cr, uid, context: 'draft',
                'today_date': fields.date.context_today,
                'emission_date': fields.date.context_today,
                'date_of_receipt': fields.date.context_today,
                'delivery_date': fields.date.context_today,
                'company_id': lambda s, cr, uid,
                        c: s.pool.get('res.company').\
                            _company_default_get(cr, uid,
                                                 'df.finance.document',
                                                 context=c),
                'company_bank_account_id': lambda self, cr, uid, context=None:
                                 context['cb_comp'] if context and 'cb_comp' in
                                                       context else 0,
                'nature_aux': lambda self, cr, uid,
                                        context: context['nature'] if
                                                context and 'nature' in
                                                context else '',
                'partner_id': lambda self, cr, uid,
                           context: context['pr'] if
                                    context and 'pr' in context else 0,
                'partner_bank_account_id': lambda self, cr, uid,
                                        context: context['cb_pr'] if
                                                context and 'cb_pr' in
                                                context else 0,
                'reconcile': False,
                'partner_account': False,
                'partner_company_id': _set_partner_company_id,
                'have_operation': _get_operation,
                'have_advanced': _get_advanced
    }

    def sync_lines(self, cr, uid, ids, context=None):
        """
        This function sync_lines: Function allow sync document lines.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns a list of document line sync.
        """
        if context is None:
            context = {}
        if sync_lines_mutex.acquire(False):
            try:
                global FINANCIAL_DOCUMENTS
                if isinstance(ids, (int, long)):
                    ids = [ids]
                for doc in self.browse(cr, uid, ids, context=context):
                    if (doc.type in FINANCIAL_DOCUMENTS and \
                        FINANCIAL_DOCUMENTS[doc.type]['sync_lines']) or \
                       (doc.type in FINANCIAL_DOCUMENTS and context and \
                        'force_sync' in context and doc.type in \
                                                        context['force_sync']):
                        # obtain currently lines of the document
                        current_lines = []
                        if len(doc.line_ids):
                            for line in doc.line_ids:
                                if line.analytic_id:
                                    current_lines.append((line.id,
                                              line.indicator_id.id,
                                            line.analytic_id.id, line.amount))
                                else:
                                    current_lines.append((line.id,
                                              line.indicator_id.id,
                                            False, line.amount))
                        # compute term lines from reference document
                        term_lines = {}
                        if len(doc.child_ids):
                            for term in doc.child_ids:
                                if len(term.line_ids):
                                    for line in term.line_ids:
                                        if line.analytic_id:
                                            if not (line.indicator_id.id,
                                                    line.analytic_id.id) in \
                                                    term_lines.keys():
                                                term_lines.setdefault((line.\
                                                              indicator_id.id,
                                                        line.analytic_id.id),
                                                                line.amount)
                                            else:
                                                term_lines[(line.\
                                                        indicator_id.id,
                                                        line.analytic_id.id)] \
                                                        += line.amount
                                        else:
                                            if not (line.indicator_id.id,
                                                    False) in \
                                                    term_lines.keys():
                                                term_lines.setdefault((line.\
                                                              indicator_id.id,
                                                              False),
                                                              line.amount)
                                            else:
                                                term_lines[(line.\
                                                        indicator_id.id,
                                                        False)] += line.amount
                        # prepare for synchronization
                        lines = []
                        # remove lines that are not in reference lines
                        lines.extend([(2, line[0]) for line in \
                                      filter(lambda l: not (l[1], l[2]) in \
                                        term_lines.keys(), current_lines)])
                        # update lines that are in reference lines
                        lines.extend([(1, line[0],
                                       {'indicator_id': line[1],
                                        'analytic_id': line[2],
                                    'amount': term_lines[(line[1], line[2])]})
                                    for line in filter(lambda l: (l[1], l[2]) \
                                        in term_lines.keys(), current_lines)])
                        #retrieve indicator of each line for compare again
                        #reference line indicators
                        line_indicators = \
                                 [(line[1], line[2]) for line in current_lines]
                        # add term lines that has not been founded in lines
#                        for line in filter(lambda l: not l[0] \
#                                                    in line_indicators,
#                                            term_lines.iteritems()):
                        lines.extend([(0, 0, {'indicator_id': line[0][0],
                                              'analytic_id': line[0][1],
                                              'amount': line[1]})
                                    for line in filter(lambda l: not l[0] \
                                                        in line_indicators,
                                            term_lines.iteritems())])
                        self.write(cr, uid, doc.id, {'line_ids': lines},
                                   context=context)
            finally:
                sync_lines_mutex.release()

    def _check_code_uniq(self, cr, uid, ids, context=None):
        """Check out the unique document code."""
        if context is None:
            context = {}
        list_validate = ['transfer', 'onat_model', 'liquidity_letter']
        list_validate.extend(DOCUMENT_GROUP['cash'])
        list_validate.extend(DOCUMENT_GROUP['bank'])
        var = []
        flag = False
        if ids:
            document = self.browse(cr, uid, ids[0], context=context)
            # if it is a document with terms (effect or letter of credit
            # Not valid) If you still have not validated code...
            if document.type in DOCUMENT_WITH_TERMS or not document.code:
                #salir sin validar
                return True
            elif document.type not in list_validate:
                    var.extend(self.search(cr, uid, [('id', '!=', ids[0]),
                                                ('code', '=', document.code)],
                                                context=context))
            else:
                var.extend(self.search(cr, uid, [('id', '!=', ids[0]),
                                                ('code', '=', document.code),
                                                ('company_id', '=',
                                                    document.company_id.id)],
                                                context=context))
                flag = True
            if var:
                if flag:
                    for doc in self.browse(cr, uid, var, context=context):
                        if type(document.emission_date[0:4]) == type(' ') and \
                         document.emission_date[0:4] == doc.emission_date[0:4]:
                            return False
                        return True
                return False
        return True

    def _check_emission_date(self, cr, uid, ids, context=None):
        """Check out the correct emmision date."""
        if context is None:
            context = {}
        if ids:
            document = self.browse(cr, uid, ids[0], context=context)
            # If it is a document with terms (effect or letter of credit
            # Not valid)
            if document.type in DOCUMENT_WITH_TERMS:
                # Exit with no modification
                return True
            else:
                #Current date
                today_date = datetime.strftime(datetime.today(), '%Y-%m-%d')
                # DF issuance date can not be after the date
                # Current or prior to the date of account opening
                # Bank of associated company
                if document.emission_date <= today_date and \
                   document.emission_date >= \
                                    document.company_bank_account_id.open_date:
                    # Out because everything is Ok
                    return True
                else:
                    # Throws exception
                    return False

    def _find_parent_account(self, cr, uid, account_id, context=None):
        """
        This function _find_parent_account: Function that allow obtain the
        parent of of the one bank account.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param account_id: account id,
        @param context: context arguments, like lang, time zone
        @return: Returns parent of the one bank account.
        """
        company_bank_account_id = None
        if account_id:
            obj = self.pool.get('res.partner.bank').browse(cr, uid, account_id,
                                                           context=context)
            if obj.parent_id:
                return self._find_parent_account(cr, uid, obj.parent_id.id,
                                                 context=context)
            else:
                company_bank_account_id = account_id
        return company_bank_account_id

    def _check_conditions_to_set_checkbook(self, cr, uid, document,
                                                                context=None):
        """ Check out the conditions that a document must meet to
         Setearle a checkbook and returns the book
         1. That there is no associated taloanrio rightful document
         Post-dated (the documents must enter them sorted)
         2. A document is not associated with a book of acquisition date
         Back to the date of issue """
        if context is None:
            context = {}

        if document:
                # The parent bank account is obtained.
                company_bank_account_id = document.company_bank_account_id.id
                parent_company_bank_account = self._find_parent_account(cr,
                                                  uid, company_bank_account_id,
                                                  context=context)
                # The book assets is obtained for the parent bank cta
                # And type of document that is passed as a parameter and
                #whose date Number of acquisition is less than or equal
                #to the date of issuance Document
                talonary_id = self.pool.get('df.finance.talonary').search(cr,
                        uid, [('active', '=', True),
                              ('account_id', '=', parent_company_bank_account),
                              ('document_type_id', '=', document.type),
                              ('acquired_date', '<=', document.emission_date)])
                # If you found a book that meets the conditions is returned
                if talonary_id:
                    # Documents associated with the same book with Wanted
                    # Date after the date of the document, excluding
                    # The latter
                    doc_ids = self.search(cr, uid,
                            [('talonary_id', 'in', talonary_id),
                             ('emission_date', '>', document.emission_date)])
                    if doc_ids:
                        raise osv.except_osv(_('Error!'),
                          _("You can't associate a checkbook to a document "
                            "with a emission date less than the last "
                            "document associated to this checkbook."))
                    else:
                        return talonary_id
                else:
                    # Not found a book that meets the conditions
                    # Including the above date
                    raise osv.except_osv(_('Error'),
                                    _("There is not an active checkbook "
                                      "by document type, bank account and "
                                      "acquired date less or equal to the "
                                      "emission date of the document."))

    def _check_delivered_by_received_by(self, cr, uid, ids, context=None):
        """Check that delivery and received date don´t equals"""
        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.delivered_by == obj.received_by:
                return False
            else:
                return True

    def _check_due_date(self, cr, uid, ids, context=None):
        """Check that due date more than emission date."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.due_date:
                if event['parent_id']:
                    return True
                if event.due_date >= event.emission_date:
                    return True
                else:
                    return False
            return True

    def _check_delivery_date(self, cr, uid, ids, context=None):
        """Check delivery date"""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.due_date:
                if event['parent_id']:
                    return True
                if event.delivery_date >= event.emission_date and \
                                        event.delivery_date <= event.due_date:
                    return True
                else:
                    return False
            return True

    def _check_details_lines(self, cr, uid, ids, context=None):
        """Must be at least one detail line item in the financial document."""
        if context is None:
            context = {}
        if ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.type in DOCUMENT_GROUP['bank']:
                if len(obj.line_ids) == 0:
                        return False
            if obj.type in DOCUMENT_GROUP['treasury'] and\
                                                    obj.state != 'annulled':
                if obj.type not in DOCUMENT_WITH_TERMS:
                    if len(obj.line_ids) == 0:
                        return False
                return True
            return True
        return True

    def _check_date_of_receipt(self, cr, uid, ids, context=None):
        """The receipt date cannot be before the emission
        date and delivery date and after due date."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.due_date:
                if event['parent_id']:
                    return True
                if event.date_of_receipt >= event.emission_date and \
                         event.date_of_receipt <= event.due_date and \
                              event.date_of_receipt >= event.delivery_date:
                    return True
                else:
                    return False
            return True

    def _check_cross_reference_bank_account(self, cr, uid, ids, context=None):
        """The bank accounts of the document and the cross_references
        have to be of different currencies."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type in DOCUMENT_GROUP['treasury']:
                if event.cross_reference_ids:
                    for cross_reference_id in event.cross_reference_ids:
                        if ids[0] == cross_reference_id.id:
                            return True
                        if event.company_bank_account_id.currency.id !=\
                        cross_reference_id.company_bank_account_id.currency.id:
                            return True
                        else:
                            return False
        return True

    def _check_cross_reference_id(self, cr, uid, ids, context=None):
        """A document cannot be referenced to the same."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type in DOCUMENT_GROUP['treasury']:
                if event.cross_reference_ids:
                    for cross_reference_id in event.cross_reference_ids:
                        if ids[0] != cross_reference_id.id:
                            return True
                        else:
                            return False
        return True

    def _check_cross_reference_partner_id(self, cr, uid, ids, context=None):
        """The cross-reference document must have the same."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type in DOCUMENT_GROUP['treasury']:
                if event.cross_reference_ids:
                    for cross_reference_id in event.cross_reference_ids:
                        if event.partner_id.id ==\
                                            cross_reference_id.partner_id.id:
                            return True
                        else:
                            return False
        return True

    def _check_cross_reference_exists(self, cr, uid, ids, context=None):
        """Check that the cross-reference document dont exists."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type in DOCUMENT_GROUP['treasury']:
                if event.cross_reference_ids:
                    for cross_reference_id in event.cross_reference_ids:
                        var = self.search(cr, uid, [('cross_reference_ids',
                                                   '=', cross_reference_id.id),
                                                    ('id', '!=', ids[0])],
                                                    context=context)
                        if var:
                            return False
                        else:
                            return True
        return True

    def _check_child_ids_bank_account(self, cr, uid, ids, context=None):
        """The bank accounts of the document and their children have
        to be in the same currency."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type in DOCUMENT_GROUP['treasury']:
                if event.child_ids:
                    for child in event.child_ids:
                        if ids[0] == child.id:
                            return True
                        if event.company_bank_account_id.currency.id ==\
                                    child.company_bank_account_id.currency.id:
                            return True
                    else:
                        return False
        return True

    def _check_child_ids(self, cr, uid, ids, context=None):
        """The bank accounts of the document and their children
        have to be in the same currency."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type in DOCUMENT_GROUP['treasury']:
                if event.child_ids:
                    for child_id in event.child_ids:
                        if ids[0] != child_id.id:
                            return True
                        else:
                            return False
        return True

    def _check_total_amount(self, cr, uid, ids, context=None):
        """The sum of the amount of detail lines can not be greater than
        the amount of the financial document."""
        if context is None:
            context = {}
        if ids:
            event = self.browse(cr, uid, ids[0], context=context)
            if event.type == DOCUMENT_GROUP['treasury'][6]:
                return True
            if event.amount > 0 and event.state == DOCUMENT_STATUS[6]:
                if event.amount != event.amount_copy:
                    return False
                return True
            return True

    def _check_unique_indicator_id_analytic_id(self, cr, uid, lines,
                                               context=None):
        """The relation indicator and account analytic unique per document."""
        lines2 = []
        for line1 in lines:
            if lines2:
                for line2 in lines2:
                    if line1.indicator_id.id == line2.indicator_id.id and \
                        line1.analytic_id.id == line2.analytic_id.id and \
                        line1.concept_id.id == line2.concept_id.id:
                        return False
            lines2.append(line1)
        return True

    _constraints = [(_check_code_uniq,
                     "Error! The code must be unique.",
                    ['code']),
                    (_check_emission_date,
                     "Error! The emission date cannot be after today "
                     "and before the open date of company bank account.",
                    ['emission_date']),
                    (_check_due_date,
                     "Error! The due date cannot be before the emission date.",
                    ['due_date']),
                    (_check_delivery_date,
                     "Error! The delevery date cannot be before the emission "
                         "date and after due date.",
                    ['delivery_date']),
                    (_check_date_of_receipt,
                     "Error! The receipt date cannot be before the emission "
                        "date and delivery date and after due date.",
                    ['date_of_receipt']),
                    (_check_details_lines,
                    "Error! Must be at least one detail line item in the "
                        "financial document.",
                    ['line_ids']),
                    (_check_cross_reference_bank_account,
                    "Error! The bank accounts of the document and the cross_"
                    "references have to be of different currencies.",
                    ['cross_reference_ids'
                     ]),
                    (_check_child_ids_bank_account,
                    "Error! The bank accounts of the document and their "
                    "children have to be in the same currency.",
                    ['child_ids']),
                    (_check_cross_reference_id,
                    "Error! A document cannot be referenced to the same",
                    ['cross_reference_ids']),
                    (_check_cross_reference_partner_id,
                    "Error! The cross-reference document must have the same"
                    " partner that the base document",
                    ['cross_reference_ids']),
                    (_check_cross_reference_exists,
                    "Error! The cross-reference document exists",
                    ['cross_reference_ids']),
                    (_check_child_ids,
                    "Error! A document cannot be referenced to the same",
                    ['child_ids']),
                    (_check_delivered_by_received_by,
                     "Error! The person who receives the document must be"
                     " different from the person who deliver.",
                    ['delivered_by', 'received_by']),
                    (_check_total_amount,
                     "Error! The sum of the amount of detail lines can not be"
                     " greater than the amount of the financial document.",
                    ['amount', 'amount_copy']),
    ]

    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        if 'active_model' in context:
            if context['active_model'] == 'df.treasury.schedule.step1':
                    return super(df_finance_document, self).\
                        create(cr, uid, vals, context=context)
        if 'account' in context:
            onchange_result = self.onchange_company_data(cr,
                                             uid, [], vals['company_id'],
                                           context['account'], context=context)
            vals['company_bank_account_id'] = \
                            onchange_result['value']['company_bank_account_id']
        vals['company_country'] = self._get_country_company(cr, uid,
                                       vals['company_id'], context=context)
        if vals.get('type_id', False):
            cat = self.pool.get('df.finance.document.category').browse(cr, uid,
                                                           vals['type_id'],
                                                           context=context)
            cat.write({'used': True}, context=context)
        id_new = super(df_finance_document, self).create(cr, uid, vals,
                                                            context=context)
        self.document_draft(cr, uid, [id_new], context=context)
        if vals.get('child_ids', False):
            for aux1 in vals['child_ids']:
                if aux1[1]:
                    child = self.browse(cr, uid, aux1[1], context=context)
                    for obj in child:
                        if not obj.child_ids:
                            obj.write({'child_ids': id_new}, context=context)
        if vals.get('cross_reference_ids', False):
            for aux1 in vals['cross_reference_ids']:
                if aux1[1]:
                    cross = self.browse(cr, uid, aux1[1], context=context)
                    for obj in cross:
                        if not obj.cross_reference_ids:
                            obj.write({'cross_reference_ids': id_new},
                                      context=context)
        obj_ = self.browse(cr, uid, id_new, context=context)
        if obj_.line_ids:
            flag_ = self._check_unique_indicator_id_analytic_id(cr, uid,
                                                                obj_.line_ids,
                                                            context=context)
            if flag_ == False:
                raise osv.except_osv(_('Error!'),
                           _("The relation indicator and account analytic "
                             "unique per document."))
        self.sync_lines(cr, uid, id_new, context=context)
        return id_new

    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if 'active_model' in context:
            if context['active_model'] == 'df.treasury.schedule.step1':
                if context.get('create_letter', False):
                    return super(df_finance_document, self).\
                        create(cr, uid, vals, context=context)
                else:
                    return super(df_finance_document, self).write(cr, uid, ids,
                                                                  vals,
                                                               context=context)
        if 'write_term' in context:
            return super(df_finance_document, self).\
                        write(cr, uid, ids, vals, context=context)

        if vals.get('type_id', False):
            cat = self.pool.get('df.finance.document.category').browse(cr, uid,
                                                           vals['type_id'],
                                                           context=context)
            cat.write({'used': True}, context=context)
        result = super(df_finance_document, self).write(cr, uid,
                                                              ids, vals,
                                                              context=context)
        if ids:
            obj_ = self.browse(cr, uid, ids[0], context=context)
            if obj_.line_ids:
                flag_ = self._check_unique_indicator_id_analytic_id(cr, uid,
                                                                obj_.line_ids,
                                                            context=context)
                if flag_ == False:
                    raise osv.except_osv(_('Error!'),
                               _("The relation indicator and account analytic "
                                 "unique per document."))
        self.sync_lines(cr, uid, ids, context=context)
        return result

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        unlink_ids = []
        documents = self.read(cr, uid, ids, ['state'], context=context)
        if type(documents) == type([]):
            for doc in documents:
                if doc['id']:
                    obj = self.browse(cr, uid, doc['id'], context=context)
                    if obj.type in [DOCUMENT_GROUP['bank'][0],
                                    DOCUMENT_GROUP['bank'][2]]:
                        unlink_ids.append(doc['id'])
                    elif obj.type == DOCUMENT_GROUP['treasury'][6] and\
                                             doc['state'] not in ('processed'):
                        unlink_ids.append(doc['id'])
                    elif doc['state'] in ('draft'):
                        unlink_ids.append(doc['id'])
                    else:
                        raise osv.except_osv(_('Invalid action !'),
                           _('You can not delete the document in this state.'))
        elif type(documents) == type({}):
            if 'id' in documents:
                obj = self.browse(cr, uid, doc['id'], context=context)
                if obj.type == DOCUMENT_GROUP['treasury'][6] and\
                                             doc['state'] not in ('processed'):
                        unlink_ids.append(documents['id'])
            elif 'draft' in documents['state']:
                unlink_ids.append(documents['id'])
            else:
                raise osv.except_osv(_('Invalid action !'),
                        _('You can not delete the document in this state.'))
        return super(df_finance_document, self).unlink(cr, uid, unlink_ids,
                                                       context)

    def search(self, cr, uid, args, offset=0, limit=None, order=None,
               context=None, count=False):
        if context is None:
            context = {}
        ids = super(df_finance_document, self).search(cr, uid, args,
                offset, limit, order, context, count)
        flag = False
        for aux in args:
            if aux[0] == 'state':
                if aux[2] != 'bank_statement':
                    flag = True
                    break
        if context.get('bank', False) and context['bank'] == True and not flag:
            doc_obj = self.browse(cr, uid, ids, context=context)
            ids = []
            for m in doc_obj:
                if m.state not in ['processed', 'returned']:
                    ids.append(m.id)
        return ids

    def _create_status_history(self, cr, uid, ids, state, date, observations,
                               context=None):
        """
        This function _create_status_history: Function that allow create
        the status historic.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param state: state,
        @param date: date,
        @param observations: observations,
        @param context: context arguments, like lang, time zone
        @return: Create the status history of the finance document.
        """
        if context is None:
            context = {}
        historic_record = {}
        login_user = self.pool.get('res.users').browse(cr, uid, uid).name
        historic_record['user_name'] = login_user
        historic_record['finance_document_id'] = ids[0]
        historic_record['state_date'] = date
        historic_record['observations'] = observations
        historic_record['state_key'] = state
        obj_state_historic = self.pool.get('df.finance.state.historic')
        return obj_state_historic.create(cr, uid, historic_record)

    def _show_wizard_history(self, cr, uid, ids, parent_id, state_old,
                             state_new, context=None):
        """
        This function _show_wizard_history: Function that allow show the
        wizard historic.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param parent_id: parent id,
        @param state_old: old state,
        @param state_new: new state,
        @param context: context arguments, like lang, time zone
        @return: Returns a wizard in some status of the document.
        """
        if context is None:
            context = {}
        wiz = self.pool.get('df.change.state.step').browse(cr, uid, ids[0],
                                                           context=context)
        wiz_view = wiz.open_change_state(state_old, state_new, ids[0], ids[0],
                                         'df.finance.document',
                                         context=context)
        return wiz_view

    def for_call(self, cr, uid, ids, state_to, date, observations,
                 context=None):
        """
        This function for_call: Function that is called for account and change
        status the finance document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param state_to: state to,
        @param date: date,
        @param observations: observations,
        @param context: context arguments, like lang, time zone
        @return: Returns True when the document is accounting and
        her state id changed.
        """
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        state_from = obj.state
        lot = context['lot'] if 'lot' in context else ''
        state_hist_id = self._create_status_history(cr, uid, ids, state_to,
                                                date, observations, context)
        if state_to == 'bank_statement_r':
            self.write(cr, uid, ids, {'state': state_to,
                                      'status_bar': 'bank_statement'},
                       context=context)
        else:
            self.write(cr, uid, ids, {'state': state_to,
                                      'status_bar': state_to,
                                      'lot': lot}, context=context)
        if self._check_period(cr, uid, [], date, context=context):
            if state_to != 'pending':
                self.df_create_account_move(cr, uid, ids, obj, state_from,
                                        state_to, ids[0], date, state_hist_id,
                                        context=context)
        else:
            raise osv.except_osv(_("Error"), _("This period is close"))
        return True

    def document_draft(self, cr, uid, ids, context=None):
        """Spend the draft state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.type in DOCUMENT_GROUP['treasury'] and obj.nature == 'debit':
            self.write(cr, uid, ids, {'invisible_code': True}, context=context)
        date = obj.emission_date
        self._create_status_history(cr, uid, ids, 'draft', date, '',
                                    context=context)
        self.write(cr, uid, ids, {'state': 'draft', 'status_bar': 'draft'},
                   context=context)
        return True

    def document_reviewed(self, cr, uid, ids, context=None):
        """Spend the reviewed state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        date = obj.emission_date
        self._create_status_history(cr, uid, ids, 'reviewed', date, '',
                                    context=context)
        self.write(cr, uid, ids, {'state': 'reviewed',
                                  'status_bar': 'reviewed'},
                   context=context)
        return True

    def document_pend_signature(self, cr, uid, ids, context=None):
        """Spend the pend of signature state financial document and
        sets the book."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        document = self.browse(cr, uid, ids[0], context=context)
        date = document.emission_date
        if self._check_period(cr, uid, [], date, context=context):
            self._create_status_history(cr, uid, ids, 'pend_signature', date,
                                        '', context=context)
            self.write(cr, uid, ids, {'state': 'pend_signature',
                                      'status_bar': 'pend_signature'},
                                      context=context)
            talonary_data = self._setting_talonary_sequence(cr, uid, ids,
                                                            context=context)
            code = talonary_data['next_val']
            talonary_id = talonary_data['talonary_id']
            self.write(cr, uid, ids, {'invisible_code': False, 'code': code,
                                      'readonly_code': True,
                                      'talonary_id': talonary_id},
                       context=context)
            return True
        else:
            raise osv.except_osv(_("Error"), _("This period is close"))

    def document_pend_depos(self, cr, uid, ids, context=None):
        """Spend the pend of deposit state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        date = obj.emission_date
        date = context['date_pend_deposit'] if 'date_pend_deposit' in \
                                                        context else date
        flag = False
        if self._check_period(cr, uid, [], date, context=context):
            if obj.type == 'check':
                if obj.parent_id.type == 'check_income_receipt':
                    self.for_call(cr, uid, ids, 'pend_depos', date, '',
                                  context=context)
                else:
                    flag = True
            else:
                flag = True
        else:
            raise osv.except_osv(_("Error"), _("This period is close"))
        if flag:
            self._create_status_history(cr, uid, ids, 'pend_depos', date, '',
                                        context=context)
            self.write(cr, uid, ids, {'state': 'pend_depos',
                                  'status_bar': 'pend_depos'}, context=context)
        return True

    def document_transit(self, cr, uid, ids, context=None):
        """Spend the transit state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        date_ = obj.emission_date
        return self.for_call(cr, uid, ids, 'transit', date_, '',
                                      context=context)

    def document_processed(self, cr, uid, ids, context=None):
        """Spend the processed state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        wiz_view = self._show_wizard_history(cr, uid, ids, ids, obj.state,
                                             'processed', context=context)
        return wiz_view

    def document_annulled(self, cr, uid, ids, context=None):
        """Spend the annulled state financial document."""
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        wiz_view = self._show_wizard_history(cr, uid, ids, ids, obj.state,
                                             'annulled', context=context)
        return wiz_view

    def document_expired(self, cr, uid, ids, context=None):
        """Spend the expired state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.due_date and obj.due_date > today:
            raise osv.except_osv(_("Warning"),
                                _("The document can not pass the expired state"
                               " because has not reached its expiration date"))
        else:
            wiz_view = self._show_wizard_history(cr, uid, ids, ids, obj.state,
                                                 'expired', context=context)
            return wiz_view

    def document_cancelled(self, cr, uid, ids, context=None):
        """Spend the cancelled state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        wiz_view = self._show_wizard_history(cr, uid, ids, ids, obj.state,
                                             'cancelled', context=context)
        return wiz_view

    def document_confirmed(self, cr, uid, ids, context=None):
        """Spend the confirmed state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        date_ = obj.emission_date
        return self.for_call(cr, uid, ids, 'confirmed', date_, '',
                                      context=context)

    def document_pending(self, cr, uid, ids, context=None):
        """Spend the pending state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        date_ = obj.emission_date
        return self.for_call(cr, uid, ids, 'pending', date_, '',
                                      context=context)

    def document_deposited(self, cr, uid, ids, context=None):
        """Spend the deposited state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        date_ = context['date_deposit'] if 'date_deposit' in context else today
        obj = self.browse(cr, uid, ids[0], context=context)
        if 'date_deposit' in context:
            if date_ < obj.emission_date:
                raise osv.except_osv(_('Error !'),
                                _("The deposit date cannot be before the "
                                                            "emission date"))
        return self.for_call(cr, uid, ids, 'deposited', date_, '',
                                      context=context)

    def document_bank_statement(self, cr, uid, ids, context=None):
        """Spend the bank statement state financial document."""
        if context is None:
            context = {}
        flag = False
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj_doc = self.browse(cr, uid, ids[0], context=context)
        state_from = obj_doc.state
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        state_hist_id = self._create_status_history(cr, uid, ids,
                                                    'bank_statement',
                                                    today, '', context=context)
        move_id = False
        self.write(cr, uid, ids, {'state': 'bank_statement',
                              'status_bar': 'bank_statement'}, context=context)
        if self._check_period(cr, uid, [], today, context=context):
            if state_from == 'returned':
                if obj_doc.type == DOCUMENT_GROUP['treasury'][1] and \
                                                    obj_doc.nature == 'credit':
                    flag = True
                elif obj_doc.type in DOCUMENT_GROUP['bank']:
                    flag = True

                if flag:
                    self.df_create_account_move(cr, uid, ids,
                                              obj_doc, 'returned', 'processed',
                                                ids[0], today, state_hist_id,
                                                context=context)
                    move_id = self.df_create_account_move(cr, uid, ids,
                                       obj_doc, 'processed', 'bank_statement',
                                                ids[0], today, state_hist_id,
                                                context=context)
            else:
                move_id = self.df_create_account_move(cr, uid, ids, obj_doc,
                                                      state_from,
                                            'bank_statement', ids[0], today,
                                            state_hist_id, context=context)
            if state_hist_id and move_id:
                self.pool.get('df.finance.state.historic').write(cr, uid,
                                                     [state_hist_id],
                                                 {'move_id': move_id},
                                                 context=context)
            return True
        else:
            raise osv.except_osv(_("Error"),
                                _("This period is close"))

    def document_bank_statement_r(self, cr, uid, ids, context=None):
        """Spend the processed state financial document.
        It is for some docuemnt that has returned."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj_doc = self.browse(cr, uid, ids[0], context=context)
        state_from = obj_doc.state
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        state_hist_id = self._create_status_history(cr, uid, ids,
                                                    'bank_statement_r',
                                                    today, '', context=context)
        self.write(cr, uid, ids, {'state': 'bank_statement_r',
                              'status_bar': 'bank_statement'},
                   context=context)
        if self._check_period(cr, uid, [], today, context=context):
            if state_from == 'returned':
                if obj_doc.type == DOCUMENT_GROUP['treasury'][0]:
                    self.df_create_account_move(cr, uid, ids, obj_doc,
                                                state_from, 'bank_statement_r',
                                                ids[0], today, state_hist_id,
                                                context=context)
            return True
        else:
            raise osv.except_osv(_("Error"), _("This period is close"))

    def document_returned(self, cr, uid, ids, context=None):
        """Spend the returned state financial document."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        wiz_view = self._show_wizard_history(cr, uid, ids, ids, obj.state,
                                             'returned', context=context)
        return wiz_view

#    def revert(self, cr, uid, ids, context=None):
#        """Revert the accounting"""
#        account_pool = self.pool.get('account.move')
#        date = datetime.strftime(datetime.today(), '%Y-%m-%d')
#        account_pool.revert_move(cr, uid, [10000006], None, None, date, False,
#                                 context={})
#        return True

    def _convert_amount(self, cr, uid, from_currency_id, to_currency_id,
                                        from_amount, rate_date, context=None):
        """
        This function _convert_amount: Function that allow convert amount using
        tha rate.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns a converted amount.
        """
        if context is None:
            context = {}
        ctx = context.copy()
        ctx.update({'date': rate_date})
        return self.pool.get('res.currency').compute(cr, uid, from_currency_id,
                                                to_currency_id, from_amount,
                                                context=ctx)

    def _get_move_line(self, cr, uid, current_currency, company_currency,
                       partner_account_currency, rate_date, move_line, move_id,
                       journal_id, move_date, context=None):
        """
        This function _get_move_line: Function that allow obtain the move line.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param current_currency: currency of the document,
        @param company_currency: base currency of the company,
        @param bank_account_currency: currency of the company bank account,
        @param rate_date: rate date,
        @param move_line: list of move line,
        @param move_id: move id,
        @param journal_id: journal id,
        @param move_date: move date,
        @param context: context arguments, like lang, time zone
        @return: Returns a list that contains the move line.
        """
        debit = credit = amount_currency = 0.0

        #Siempre debe venir un valor mayor que 0 o por el debito o por el
        #credito
        #Si viene por el débito
        if move_line['debit'] > 0.0:

            #si la moneda es diferente a la moneda base de la compañía
            if current_currency != company_currency:
                #convierto el importe aplicando la tasa de cambio
                debit = self._convert_amount(cr, uid, current_currency,
                        company_currency, move_line['debit'], rate_date,
                                                            context=context)
            else:
                if partner_account_currency != current_currency:
                    debit = self._convert_amount(cr, uid,
                             partner_account_currency, current_currency,
                             move_line['debit'], rate_date, context=context)
                else:
                    debit = move_line['debit']

        #Si viene por el crédito
        else:
            #si la moneda es diferente a la moneda base de la compañía
            if current_currency != company_currency:
                #convierto el importe aplicando la tasa de cambio
                credit = self._convert_amount(cr, uid, current_currency,
                        company_currency, move_line['credit'], rate_date,
                                                            context=context)
            else:
                if partner_account_currency != current_currency:
                    credit = self._convert_amount(cr, uid,
                             partner_account_currency, current_currency,
                             move_line['credit'], rate_date, context=context)
                else:
                    credit = move_line['credit']

        move_line = {
                'name': move_line['name'],
                'debit': debit,
                'credit': credit,
                'account_id': move_line['account_id'],
                'move_id': move_id,
                'journal_id': journal_id,
                'period_id': self._get_period(cr, uid, move_date,
                                              context=context),
                'partner_id': move_line['partner_id'],
                'currency_id': \
                        company_currency != partner_account_currency and \
                                            partner_account_currency or False,
                'amount_currency': \
                            company_currency != partner_account_currency and \
                                                        amount_currency or 0.0,
                'date': move_date,
                'date_maturity': move_line['date_maturity'],
                'analytic_account_id': move_line['analytic_account_id'] if\
                                'analytic_account_id' in move_line else False,
                'indicator_id': move_line['indicator_id'] if 'indicator_id'\
                                 in move_line else False,
            }

        return move_line

    def _create_account_move(self, cr, uid, move_date, move_data,
                            move_lines_data, current_currency,
                            company_currency, partner_account_currency,
                            rate_date, context=None):
        """
        This function _create_account_move: Function that create a
        account move.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param current_currency: currency of the document,
        @param company_currency: base currency of the company,
        @param partner_account_currency: currency of the partner bank account,
        @param rate_date: rate date,
        @param context: context arguments, like lang, time zone
        @return: Returns a id of the created move.
        """
        if context is None:
            context = {}

        move_pool = self.pool.get('account.move')
        move_line_pool = self.pool.get('account.move.line')

        # Crea el asiento contable
        move_id = move_pool.create(cr, uid, move_data, context=context)

        for i in range(len(move_lines_data)):
            move_line = self._get_move_line(cr, uid, current_currency,
                                   company_currency, partner_account_currency,
                                   rate_date, move_lines_data[i], move_id,
                                   move_data['journal_id'], move_date, context)
            move_line_pool.create(cr, uid, move_line, context)

        # Lo postea
        move_pool.button_validate(cr, uid, [move_id], context)
        return move_id

    def _get_finance_document_account_move(self, cr, uid, document, move_date,
                                           context=None):
        """
        This function _get_finance_document_account_move: Function that
        obtain the move data.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param document: document,
        @param move_date: move date,
        @param context: context arguments, like lang, time zone
        @return: Returns a dict that contain tha move data.
        """
        seq_obj = self.pool.get('ir.sequence')

        #Si el documento tiene definido el código
        if document.journal_id.sequence_id:
            name = seq_obj.next_by_id(cr, uid, document.journal_id.\
                                                            sequence_id.id)
        else:
            raise osv.except_osv(_('Error !'),
                            _("Please define a sequence on the journal!"))

        if name:
            ref = name.replace('/', '')
        else:
            raise osv.except_osv(_('Error'),
                                 _('No sequence actived on the journal.'))

        module = ''
        if document.type in DOCUMENT_GROUP['bank']:
            module = 'bank'
        elif document.type in DOCUMENT_GROUP['cash']:
            module = 'cash'
        if document.type in DOCUMENT_GROUP['treasury']:
            module = 'treasury'

        nature_aux = document.nature
        for i in range(len(DOCUMENT_NATURE)):
            if DOCUMENT_NATURE[i][0] == nature_aux:
                nature_aux = _(DOCUMENT_NATURE[i][1])
                break

        type_aux = document.type
        for i in range(len(DOCUMENT_TYPES)):
            if DOCUMENT_TYPES[i][0] == type_aux:
                type_aux = _(DOCUMENT_TYPES[i][1])
                break

        state_aux = document.state
        for i in range(len(DOCUMENT_STATUS)):
            if DOCUMENT_STATUS[i][0] == state_aux:
                state_aux = _(DOCUMENT_STATUS[i][1])
                break

        narration = _('Accounting document type ') + type_aux + ' ' + \
                    _('and nature ') + nature_aux + ' ' + \
                    _('in the state ') + state_aux
        #datos del asiento
        move_data = {
                     'name': name,
                     'journal_id': document.journal_id.id,
                     'narration': narration,
                     'date': move_date,
                     'ref': ref,
                     'module': module,
                     'period_id': self._get_period(cr, uid, move_date, context)
                     }

        return move_data

    def df_create_account_move(self, cr, uid, ids, document, state_from,
                               state_to, doc_id, date, state_hist_id,
                               context=None):
        """
        This function df_create_account_move: Function that allow obtain
        the account, generate the move and write the move id in the
        historic table.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param document: document,
        @param state_from: state from,
        @param state_to: state to,
        @param doc_id: document id,
        @param date: date,
        @param state_hist_id: state historic id,
        @param context: context arguments, like lang, time zone
        @return: Returns True when the move was created.
        """
        move_lines_data = self._account_select(cr, uid, doc_id, state_from,
                                               state_to, context=context)
        if move_lines_data:
            move_id = self.finance_document_create_account_move(cr, uid,
                                       [doc_id], date, state_from, state_to,
                                       move_lines_data, context=context)
            if state_hist_id:
                self.pool.get('df.finance.state.historic').write(cr, uid,
                                         [state_hist_id], {'move_id': move_id})
        return True

    def finance_document_create_account_move(self, cr, uid, ids, move_date,
                                        state_from, state_to, move_lines_data,
                                        context=None):
        """
        This function finance_document_create_account_move: Function that
        compare the currency document and currency company and generate the
        operation according the result obteined.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param move_date: move date,
        @param state_from: state from,
        @param state_to: state to,
        @param move_lines_data: move lines data,
        @param context: context arguments, like lang, time zone
        @return: Returns the move id created.
        """
        if context is None:
            context = {}
        rate_date = False
        for document in self.browse(cr, uid, ids, context=context):
            move_data = self._get_finance_document_account_move(cr, uid,
                                            document, move_date, context)

            current_currency = document.currency_id.id
            company_currency = document.journal_id.company_id.currency_id.id
            partner_account_currency = \
                                document.partner_bank_account_id.currency.id
            #Si las monedas son diferentes es cuando tiene sentido aplicar
            #tasa de cambio
            if current_currency != company_currency:
                #Obtengo la fecha de la tasa de cambio a aplicar
                #si tiene el DF tiene valor el campo first_move_date
                #al resto de los asientos le aplico la misma tasa
                if document.first_move_date:
                    rate_date = document.first_move_date
                else:
                    #primer asiento del documento
                    #se toma la tasa de la fecha del asiento
                    rate_date = move_date

            #aquí se contabiliza
            move_id = self._create_account_move(cr, uid, move_date, move_data,
                                    move_lines_data, current_currency,
                                    company_currency, partner_account_currency,
                                    rate_date, context)
            if not document.first_move_date:
                self.write(cr, uid, ids,
                           {'first_move_date': move_date},
                           context=context)
        return move_id

df_finance_document()
