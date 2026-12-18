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
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_NATURE


class df_finance_document_category(osv.osv):
    """
    This class allows you to define the categories of
    financial documents.
    used: type boolean,
    bank_doc: type boolean,
    bank_doc_nature: type boolean,
    name: type char, help="Category's Name.",
    acronym: type char, help="Category's Acronym.",
    doc_ids: type one2many,
    type_id: type many2one, help="Document's Type.",
    type: type related,
    nature: type selection, help="Document's Nature.", " Credit or debit.",
    indicator_id: type many2one, domain="[('type', '=', 'normal')]",
    help="Default financial indicator for category´ documents.",
    company_id: type many2one, help="Company related to this category",
    _check_unique_type_id_nature_name: The relation type,
    name and nature must be unique per category of document,
    _check_unique_type_id_nature_acronym: The relation type,
    acronym and nature must be unique per category of document,
    """
    _name = 'df.finance.document.category'
    _order = 'id'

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
        var = []
        if ids:
            for parent in self.browse(cr, uid, ids, context):
                var.append((parent.id, (parent.name and \
                        (parent.name + ' - ' + parent.acronym) or '')))
            return var
        else:
            return var

    def onchange_indicator(self, cr, uid, ids, indicator_id, type_id, nature,
                           context=None):
        """
        This onchange onchange_indicator: Onchange allows you to filter
        the indicators displayed by the type and nature
        of the selected document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param indicator_id: indicator id,
        @param type_id: type id,
        @param nature: nature,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the indicators value.
        """
        res = {}
        if context is None:
            context = {}
        if indicator_id and type_id and nature:
            ind_obj = self.pool.get('df.indicator').browse(cr, uid,
                                                           indicator_id,
                                                           context=context)
            type_obj = self.pool.get('df.finance.document.type').browse(cr,
                                                            uid, type_id,
                                                            context=context)
            if type_obj.type in DOCUMENT_GROUP['treasury'] and \
                                                        not ind_obj.treasury:
                res['indicator_id'] = None
            elif type_obj.type in DOCUMENT_GROUP['cash'] and not ind_obj.cash:
                res['indicator_id'] = None
            elif type_obj.type in DOCUMENT_GROUP['bank'] and not ind_obj.bank:
                res['indicator_id'] = None
#              Version 2.0 Indicadores
#            if ind_obj.nature == 'income' and nature == 'debit':
            if ind_obj.income and nature == 'debit':
                res['indicator_id'] = None
#              Version 2.0 Indicadores
#            elif ind_obj.nature == 'outcome' and nature == 'credit':
            elif ind_obj.outcome and nature == 'credit':
                res['indicator_id'] = None
            elif ind_obj.type != 'normal':
                res['indicator_id'] = None
        return {'value': res}

    def onchange_indicator_search(self, cr, uid, ids, type_id, nature,
                                  context=None):
        """
        This onchange onchange_indicator_search: Onchange allows you to filter
        the indicators displayed by the type and nature
        of the selected document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param type_id: type id,
        @param nature: nature,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the filter of
        indicators displayed by the type and nature of the selected document.
        """
        if context is None:
            context = {}
        var = []
        res = {}
        domain = ('type', '=', 'normal')
        var.append(domain)
        if nature:
#             Version 2.0 Indicadores
#            domain = ('nature', '=', 'income')
            domain = ('income', '=', True)
            domain = ('outcome', '=', False)
            if nature == 'debit':
#                 Version 2.0 Indicadores
#                domain = ('nature', '=', 'outcome')
                domain = ('outcome', '=', True)
                domain = ('income', '=', False)
            var.append(domain)

        if type_id:
            type_pool = self.pool.get('df.finance.document.type')
            type_obj = type_pool.browse(cr, uid, type_id, context=context)
            if type_obj.type in DOCUMENT_GROUP['bank']:
                domain = ('bank', '=', True)
                var.append(domain)
            if type_obj.type in DOCUMENT_GROUP['cash']:
                domain = ('cash', '=', True)
                var.append(domain)
            if type_obj.type in DOCUMENT_GROUP['treasury']:
                domain = ('treasury', '=', True)
                var.append(domain)
            case1 = [DOCUMENT_GROUP['bank'][0],
                     DOCUMENT_GROUP['bank'][1]]
            if type_obj.type in case1:
                res['bank_doc'] = True
                res['nature'] = 'debit'
            else:
                res['bank_doc'] = False

            cash_lis1 = [DOCUMENT_GROUP['cash'][0],
                         DOCUMENT_GROUP['cash'][1],
                         DOCUMENT_GROUP['cash'][7]]
            cash_lis2 = [include for include in DOCUMENT_GROUP['cash'] \
                                                if include not in cash_lis1]
            if type_obj.type in DOCUMENT_GROUP['bank']:
                if type_obj.type != DOCUMENT_GROUP['bank'][2]:
                    res['bank_doc_nature'] = True
                else:
                    res['bank_doc_nature'] = False
                if type_obj.type == DOCUMENT_GROUP['bank'][3]:
                    res['nature'] = 'credit'
                elif type_obj.type == DOCUMENT_GROUP['bank'][2]:
                    res['bank_doc_nature'] = False
                elif type_obj.type == DOCUMENT_GROUP['bank'][4]:
                    res['nature'] = 'debit'
            elif type_obj.type in cash_lis1:
                res['nature'] = 'credit'
                res['bank_doc_nature'] = True
            elif type_obj.type in cash_lis2:
                res['nature'] = 'debit'
                res['bank_doc_nature'] = True
            else:
                res['bank_doc_nature'] = False
        return {'domain': {'indicator_id': var}, 'value': res}

    _columns = {
                'used':
                    fields.boolean('Used in Document', invisible=True),
                'bank_doc':
                    fields.boolean('Bank Document', invisible=True,
                                   store=False),
                'bank_doc_nature':
                    fields.boolean('Bank Document Nature', invisible=True,
                                   store=False),
                'name':
                    fields.char('Name', size=64, required=True,
                                help="Category's Name."),
                'acronym':
                    fields.char('Acronym', size=8, required=True,
                                help="Category's Acronym."),
                'doc_ids':
                    fields.one2many('df.finance.document', 'type_id',
                                                                'Documents'),
                'type_id':
                    fields.many2one('df.finance.document.type', 'Type',
                                    required=True,
                                    help="Document's Type."),
                'type':
                    fields.related('type_id', 'type', type='char',
                                   string='Test'),
                'nature':
                    fields.selection(DOCUMENT_NATURE, 'Nature',
                                     required=True,
                                     help="Document's Nature."
                                        " Credit or debit."),
                'indicator_id':
                    fields.many2one('df.indicator', 'Default Indicator',
                                    domain="[('type', '=', 'normal')]",
                                    help="Default financial indicator for "
                                                    "category´ documents."),
                'company_id': fields.many2one('res.company', 'Company',
                                    required=True, select=1,
                                    help="Company related to this category"),

    }

    _defaults = {
                 'used': False,
                 'bank_doc': False,
                 'bank_doc_nature': False,
                 'company_id': lambda self, cr, uid, c: self.pool.\
                        get('res.users').browse(cr, uid, uid, c).company_id.id,
    }

    def default_get(self, cr, uid, fields, context=None):
        """
        This function default_get: Function that make by default
        type and nature values.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: list of field,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the type and nature values.
        """
        type_doc = context.get('type', False)
        nature = context.get('nature', False)
        res = super(df_finance_document_category, self).default_get(cr,
                                        uid, fields, context=context)
        if type_doc and nature:
            type_doc_id = self.pool.get('df.finance.document.type').search(cr,
                                                                           uid,
                                            [('type', '=', type_doc)],
                                            context=context)
            if type_doc_id:
                res['type_id'] = type_doc_id[0]
                res['nature'] = nature
        return res

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function that allows you to filter
        the indicators displayed by the type and nature
        of the selected document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view id,
        @param view_type: view type,
        @param context: context arguments, like lang, time zone,
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return: Returns the filter of the indicators displayed by the
        type and nature of the selected document.
        """
        if context is None:
            context = {}
        res = super(df_finance_document_category, self).fields_view_get(cr,
                                                                        user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        if view_type == 'form':
#            domain = [('child_ids', '=', None)]
            domain = [('type', '=', 'normal')]
            if context.get('nature', False) == 'debit':
#                  Version 2.0 Indicadores
#                domain.append(('nature', '=', 'outcome'))
                domain.append(('outcome', '=', True))
            elif context.get('nature', False) == 'credit':
#                  Version 2.0 Indicadores
#                domain.append(('nature', '=', 'income'))
                domain.append(('income', '=', True))

            if context.get('type', False) in DOCUMENT_GROUP['bank']:
                domain.append(('bank', '=', True))
            if context.get('type', False) in DOCUMENT_GROUP['cash']:
                domain.append(('cash', '=', True))
            if context.get('type', False) in DOCUMENT_GROUP['treasury']:
                domain.append(('treasury', '=', True))

            res['fields']['indicator_id']['domain'] = domain

        return res

    def _check_unique_type_id_nature_name(self, cr, uid, ids, context=None):
        """Checks that the type, nature and name combination is not repeated
        in the categories of documents. """
        local = self.browse(cr, uid, ids[0], context=context)
        var = self.search(cr, uid, [('type_id', '=', local.type_id.id),
                                    ('nature', '=', local.nature),
                                    ('name', '=', local.name),
                                    ('id', '!=', local.id),
                                    ('company_id', '=', local.company_id.id)], context=None)
        if var:
            return False
        return True

    def _check_unique_type_id_nature_acronym(self, cr, uid, ids, context=None):
        """Checks that the type, nature and symbol combination
        is not repeated in the categories of documents. """
        local = self.browse(cr, uid, ids[0], context=context)
        var = self.search(cr, uid, [('type_id', '=', local.type_id.id),
                                    ('nature', '=', local.nature),
                                    ('acronym', '=', local.acronym),
                                    ('id', '!=', local.id),
                                    ('company_id', '=', local.company_id.id)], context=None)
        if var:
            return False
        return True

    _constraints = [
                    (_check_unique_type_id_nature_name,
                        "The relation type, name and nature must be unique per"
                             " category of document!",
                        ['type_id', 'nature', 'name']),
                    (_check_unique_type_id_nature_acronym,
                        "The relation type, acronym and nature must be unique"
                             " per category of document!",
                        ['type_id', 'nature', 'acronym'])
    ]

    def unlink(self, cr, uid, ids, context=None):
        """Controls the elimination of a category that is being
        used in any financial document."""
        if context is None:
            context = {}
        acc_doc = False
        pool_document = self.pool.get('df.finance.document')
        document_ids = pool_document.search(cr, uid, [])
        document_obj = pool_document.browse(cr, uid, document_ids,
                                            context=context)
        mycategory = self.browse(cr, uid, ids[0], context=context)
        doc = ''
        module = ''
        for aux in document_obj:
            if aux.type_id.id == mycategory.id:
                for i in range(len(DOCUMENT_TYPES)):
                    if DOCUMENT_TYPES[i][0] == aux.type_id.type:
                        doc = _(DOCUMENT_TYPES[i][1])
                        break
                if aux.type_id.type in DOCUMENT_GROUP['bank']:
                    module = _('bank')
                elif aux.type_id.type in DOCUMENT_GROUP['cash']:
                    module = _('cash')
                else:
                    module = _('treasury')
                acc_doc = True
                break

        if acc_doc:
            raise osv.except_osv(_("Warning"),
                              _("You can not delete this category because ") +
                              _("it is associated with a ") + _(doc) +
                              _(" of ") + module)
        else:
            return super(df_finance_document_category, self).\
                                        unlink(cr, uid, ids, context=context)

df_finance_document_category()
