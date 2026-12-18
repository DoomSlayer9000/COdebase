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
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_TYPES


class df_bank_account(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
    element of this model. If there is an associated financial
    document can not delete this item.
    It´s a inherit of the res.partner.bank class.
    """
    _name = 'res.partner.bank'
    _inherit = 'res.partner.bank'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        list_check = []
        pool_doc = self.pool.get('df.finance.document')
        doc_cba_ids = pool_doc.search(cr, uid,
                             [('company_bank_account_id', 'in', ids)], limit=1)
        doc_pba_ids = pool_doc.search(cr, uid,
                             [('partner_bank_account_id', 'in', ids)], limit=1)
        if doc_cba_ids:
            list_check = doc_cba_ids
        elif doc_pba_ids and list_check == []:
            list_check = doc_pba_ids
        if list_check:
            doc_obj = pool_doc.browse(cr, uid, list_check[0])
            type_doc = doc_obj.type_id.type_id.type
            module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                   context=context)
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == type_doc:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
               _("delete this bank account because it is associated with a ") +
               _(type_doc) + _(' of ') + module)
        return super(df_bank_account, self).unlink(cr, uid, ids, context)

df_bank_account()


class df_account_analytic_account_inherit(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
   element of this model. If there is an associated financial
   document can not delete this item.
   It´s a inherit of the account.analytic.account class.
   """
    _name = 'account.analytic.account'
    _inherit = 'account.analytic.account'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_doc_line = self.pool.get('df.finance.document.line')
        pool_doc = self.pool.get('df.finance.document')
        line_doc_aa_ids = pool_doc_line.search(cr, uid,
                                         [('analytic_id', 'in', ids)], limit=1)
        if line_doc_aa_ids:
            line_obj = pool_doc_line.browse(cr, uid, line_doc_aa_ids[0])
            type_doc = line_obj.document_id.type_id.type_id.type
            module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                   context=context)
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == type_doc:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
                _('delete this analytic account because it is associated ') +
                _('with a ') + _(type_doc) + _(' of ') + module)
        return super(df_account_analytic_account_inherit, self).unlink(cr, uid,
                                                          ids, context=context)

df_account_analytic_account_inherit()


class df_indicator_inherit(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
   element of this model. If there is an associated financial
   document can not delete this item.
   It´s a inherit of the df.indicator class.
   cash: type boolean, help='To be used in Cash',
   bank: type boolean, help='To be used in Bank',
   treasury: type boolean, help='To be used in Treasury',
   """
    _name = 'df.indicator'
    _inherit = 'df.indicator'

    _columns = {
        'cash': fields.boolean('Cash', required=True, \
                        help='To be used in Cash'),
        'bank': fields.boolean('Bank', required=True, \
                        help='To be used in Bank'),
        'treasury': fields.boolean('Treasury', required=True, \
                        help='To be used in Treasury'),
    }

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        check = False
        pool_doc_line = self.pool.get('df.finance.document.line')
        pool_doc_cat = self.pool.get('df.finance.document.category')
        pool_doc = self.pool.get('df.finance.document')
        line_doc_i_ids = pool_doc_line.search(cr, uid,
                                        [('indicator_id', 'in', ids)], limit=1)
        cat_doc_i_ids = pool_doc_cat.search(cr, uid,
                                        [('indicator_id', 'in', ids)], limit=1)
        if line_doc_i_ids:
#            list_check = line_doc_i_ids
            line_obj = pool_doc_line.browse(cr, uid, line_doc_i_ids[0])
            type_doc = line_obj.document_id.type_id.type_id.type
            module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                   context=context)
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == type_doc:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
              _('delete this indicator because it is associated ') +
              _('with a detail line of a ') + _(type_doc) + _(' of ') + module)
        elif cat_doc_i_ids and check == False:
            cat_obj = pool_doc_cat.browse(cr, uid, cat_doc_i_ids[0])
            name_cat = cat_obj.name
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
                _('delete this indicator account because it is associated ') +
                _('with a category') + _(name_cat))
        return super(df_indicator_inherit, self).unlink(cr, uid, ids,
                                                        context=context)

df_indicator_inherit()


class df_partner_inherit(osv.osv):
    """
    This class is redefined to change the behavior of some
   functions of the model and others were added.
   It´s a inherit of the res.partner class.
   employee_id: type many2one, domain=[('job_id', '!=', False),
    help="Employee associated whit this partner"),
   """
    _name = 'res.partner'
    _inherit = 'res.partner'

    def onchange_employee_id(self, cr, uid, ids, employee_id, context=None):
        """
        This onchange onchange_employee_id: Onchange that shows field to
        select the employee and hence the name of the partner with
        the selected employee name field is populated if this partner
        is defined as a field employee.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param employee_id: employee id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the partner full name.
        """
        if context is None:
            context = {}
        res = {}
        if employee_id:
            employee = self.pool.get('hr.employee').browse(cr, uid,
                                               employee_id, context=context)
            res['name'] = employee.full_name
        return {'value': res}

    def onchange_partner_employee(self, cr, uid, ids, employee, context=None):
        """
        This onchange onchange_partner_employee: Onchange that cleans
        the fields associated to the view that the partner is an employee.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param employee: employee,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the name and employee_id
        field cleans if the employee field not is marked.
        """
        if context is None:
            context = {}
        res = {}
        if not employee:
            res['name'] = " "
            res['employee_id'] = False
        return {'value': res}

    _columns = {
                'employee_id':
                    fields.many2one('hr.employee', 'Employee',
                             domain=[('job_id', '!=', False),
                                     ('active', '=', True)],
                                help="Employee associated whit this partner"),
}

    def write(self, cr, uid, ids, vals, context=None):
        """Enables or disables a partner who has been
        declared as an employee. """
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if 'employee' in vals and not vals['employee']:
            for obj in self.browse(cr, uid, ids, context=context):
                if obj.employee_id:
                    obj.employee_id.write({'active': False}, context=context)
        return super(df_partner_inherit, self).write(cr, uid, ids, vals,
                                                      context=context)

    def unlink(self, cr, uid, ids, context=None):
        """Controls the removal of a partner that is associated
        with a financial document. """
        if context is None:
            context = {}
        pool_doc = self.pool.get('df.finance.document')
        doc_p_ids = pool_doc.search(cr, uid, [('partner_id', 'in', ids)],
                                    limit=1)
        if doc_p_ids:
            doc_obj = pool_doc.browse(cr, uid, doc_p_ids[0])
            type_doc = doc_obj.type_id.type_id.type
            module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                   context=context)
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == type_doc:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
                     _('delete a partner because it is associated with a ') +
                     _(type_doc) + _(' of ') + module)
        return super(df_partner_inherit, self).unlink(cr, uid, ids,
                                                      context=context)

df_partner_inherit()


class df_company_inherit(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
   element of this model. If there is an associated financial
   document can not delete this item.
   It´s a inherit whit the res.company class.
   """
    _name = 'res.company'
    _inherit = 'res.company'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_doc = self.pool.get('df.finance.document')
        doc_comp_ids = pool_doc.search(cr, uid, [('company_id', 'in', ids)],
                                       limit=1)
        if doc_comp_ids:
            doc_obj = pool_doc.browse(cr, uid, doc_comp_ids[0])
            type_doc = doc_obj.type_id.type_id.type
            module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                   context=context)
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == type_doc:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
             _('delete this company because it is associated with a ') +
             _(type_doc) + _(' of ') + module)
        return super(df_company_inherit, self).unlink(cr, uid, ids,
                                                      context=context)

df_company_inherit()


class df_account_period_inherit(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
   element of this model. If there is an associated financial
   document can not delete this item.
   It´s a inherit whit the account.period class.
   """
    _name = 'account.period'
    _inherit = 'account.period'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_doc = self.pool.get('df.finance.document')
        doc_period_ids = pool_doc.search(cr, uid, [('period_id', 'in', ids)],
                                         limit=1)
        if doc_period_ids:
            doc_obj = pool_doc.browse(cr, uid, doc_period_ids[0])
            type_doc = doc_obj.type_id.type_id.type
            module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                   context=context)
            for i in range(len(DOCUMENT_TYPES)):
                if DOCUMENT_TYPES[i][0] == type_doc:
                    type_doc = _(DOCUMENT_TYPES[i][1])
                    break
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
             _('delete this period because it is associated with a ') +
             _(type_doc) + _(' of ') + module)
        return super(df_account_period_inherit, self).unlink(cr, uid, ids,
                                                             context=context)

df_account_period_inherit()


class df_res_user_inherit(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
   element of this model. If there is an associated financial
   document can not delete this item.
   It´s a inherit whit the res.users class.
   """
    _name = 'res.users'
    _inherit = 'res.users'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for obj_id in ids:
            list_check = []
            type_doc = ''
            module = ''
            pool_doc = self.pool.get('df.finance.document')
            compare = 'res.users,' + str(obj_id)
            doc_received_ids = pool_doc.search(cr, uid,
                                      [('received_by', '=', compare)], limit=1)
            doc_delivered_ids = pool_doc.search(cr, uid,
                                     [('delivered_by', '=', compare)], limit=1)
            if doc_received_ids:
                list_check = doc_received_ids
            elif doc_delivered_ids and list_check == []:
                list_check = doc_delivered_ids
            if list_check:
                doc_obj = pool_doc.browse(cr, uid, list_check[0])
                type_doc = doc_obj.type_id.type_id.type
                module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                       context=context)
                for i in range(len(DOCUMENT_TYPES)):
                    if DOCUMENT_TYPES[i][0] == type_doc:
                        type_doc = _(DOCUMENT_TYPES[i][1])
                        break
                raise osv.except_osv(_('Invalid action !'), _('You can not ') +
                    _('delete this user because it is associated with a ') +
                    _(type_doc) + _(' of ') + module)
        return super(df_res_user_inherit, self).unlink(cr, uid, ids,
                                                       context=context)

df_res_user_inherit()


class df_res_partner_address_inherit(osv.osv):
    """
    This class is redefined to change the behavior when deleting an
   element of this model. If there is an associated financial
   document can not delete this item.
   It´s a inherit whit the res.partner.address class.
   """
    _name = 'res.partner.address'
    _inherit = 'res.partner.address'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for obj_id in ids:
            list_check = []
            type_doc = ''
            module = ''
            pool_doc = self.pool.get('df.finance.document')
            compare = 'res.partner.address,' + str(obj_id)
            doc_received_ids = pool_doc.search(cr, uid,
                                      [('received_by', '=', compare)], limit=1)
            doc_delivered_ids = pool_doc.search(cr, uid,
                                     [('delivered_by', '=', compare)], limit=1)
            if doc_received_ids:
                list_check = doc_received_ids
            elif doc_delivered_ids and list_check == []:
                list_check = doc_delivered_ids
            if list_check:
                doc_rec_obj = pool_doc.browse(cr, uid, list_check[0])
                type_doc = doc_rec_obj.type_id.type_id.type
                module = pool_doc._check_type_in_group(cr, uid, ids, type_doc,
                                                       context=context)
                for i in range(len(DOCUMENT_TYPES)):
                    if DOCUMENT_TYPES[i][0] == type_doc:
                        type_doc = _(DOCUMENT_TYPES[i][1])
                        break
                raise osv.except_osv(_('Invalid action !'), _('You can not ') +
                    _('delete this contact because it is associated with a ') +
                    _(type_doc) + _(' of ') + module)
        return super(df_res_partner_address_inherit, self).unlink(cr, uid, ids,
                                                               context=context)

df_res_partner_address_inherit()
