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
from lxml import etree
import tools
import decimal_precision as dp
from datetime import datetime
from datetime import date
from openerp.addons.df_finance.df_finance_commons import STATE_TRANSITION_GROUP


class df_finance_document_inherit(osv.osv):
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'
    _description = "Base Document"

    def _get_approval_default(self, cr, uid, context=None):
        if context is None:
            context = {}
        ov_obj = self.pool.get('df.approval.member.config')
        approval_default_ids = ov_obj.search(cr, uid, [], context=context)
        approval_default_list = []
        for ov in approval_default_ids:
            obj = ov_obj.browse(cr, uid, ov, context=context)
            approval_default_list.append((0, 0, {'df_approval_id': ov,
                         'member_approve_level': obj.member_approve_level,
                         'member_id': obj.member_id.id,
                         'member_job_id': obj.member_job_id.id,
                         }))
        return approval_default_list

    def _all_parties_approved(self, cr, uid, ids, field_name, args,
                              context=None):
        result = {}
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            rejecteds = [approver.id for approver in doc.approval_ids\
                         if not approver.approved] or []
            result[doc.id] = (len(rejecteds) <= 0)
            if (len(rejecteds) <= 0):
                if doc.type in STATE_TRANSITION_GROUP['group1']:
                    doc.document_transit()

        return result

    def _all_parties_approved_search(self, cr, uid, obj, name, args,
                                     context=None):
        ids = self._all_parties_approved(cr, uid, self.search(cr, uid, [],
                                                          context=context),
                                         name, args, context=context)
        left, operator, value = args[0]
        if operator == '=':
            operator = '=='
        result = [doc_id for doc_id, is_approved in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and\
                                                operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('is_approved %s value' %\
                                             (operator))] or []
        return [('id', 'in', result)]

    def onchange_transit_button(self, cr, uid, ids, approval_ids,
                                context=None):
        res = {}
        if context is None:
            context = {}
        res['hide_btn_transit'] = False
        if approval_ids:
            res['hide_btn_transit'] = True
        return {'value': res}

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        if context is None:
            context = {}

        result = super(df_finance_document_inherit, self)._hidden_button_form(
                                                              cr, uid, ids,
                                                              field, arg,
                                                              context=context)
        documents = self.browse(cr, uid, ids, context=context)
        for document in documents:
            if document.state == 'pend_signature':
                result[document.id]['hide_btn_transit'] = True
                if not document.approval_ids:
                    result[document.id]['hide_btn_transit'] = False

        return result

    def _approval2doc(self, cr, uid, ids, context=None):
        """ return the approval's document approved"""
        result = {}
        for approval in self.pool.get('df.approval.member').browse(cr, uid,
                                                     ids, context=context):
            result[approval.df_approval_id.id] = True
        return result.keys()

    _columns = {
                'approval_ids':
                    fields.one2many('df.approval.member', 'df_approval_id',
                                    'Approval Member',
                                    help="People who pass the document"),
                'approved':
                    fields.function(_all_parties_approved,
                                    fnct_search=_all_parties_approved_search,
                                    type='boolean', string='Approved',
                                    method=True,
                                    store={
                                           'df.approval.member':
                                                (_approval2doc, ['approved'],
                                                                        10),
                                           },
                                    invisible=True,
                                    ),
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
    }

    _defaults = {
                'approval_ids': _get_approval_default,
                'approved': False,
    }

df_finance_document_inherit()


class df_treasury_credit_letter_inherit(osv.osv):
    _name = 'df.treasury.credit.letter'
    _inherit = 'df.treasury.credit.letter'
    _description = "Credit letter"

    def _get_approval_default(self, cr, uid, context=None):
        if context is None:
            context = {}
        ov_obj = self.pool.get('df.approval.member.config')
        approval_default_ids = ov_obj.search(cr, uid, [], context=context)
        approval_default_list = []
        for ov in approval_default_ids:
            obj = ov_obj.browse(cr, uid, ov, context=context)
            approval_default_list.append((0, 0, {'cl_approval_id': ov,
                         'member_approve_level': obj.member_approve_level,
                         'member_id': obj.member_id.id,
                         'member_job_id': obj.member_job_id.id,
                         }))
        return approval_default_list

    def _all_parties_approved(self, cr, uid, ids, field_name, args,
                              context=None):
        result = {}
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            rejecteds = [approver.id for approver in doc.approval_ids\
                         if not approver.approved] or []
            result[doc.id] = (len(rejecteds) <= 0)
            if (len(rejecteds) <= 0):
                if doc.type in STATE_TRANSITION_GROUP['group2']:
                    if doc.type == 'credit_letter':
                        doc.credit_letter_pending()
        return result

    def _all_parties_approved_search(self, cr, uid, obj, name, args,
                                     context=None):
        ids = self._all_parties_approved(cr, uid, self.search(cr, uid, [],
                                                          context=context),
                                         name, args, context=context)
        left, operator, value = args[0]
        if operator == '=':
            operator = '=='
        result = [doc_id for doc_id, is_approved in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and\
                                                operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('is_approved %s value' %\
                                             (operator))] or []
        return [('id', 'in', result)]

    def onchange_pending_button(self, cr, uid, ids, credit_letter_ids,
                                approval_ids, context=None):
        res = {}
        if context is None:
            context = {}
        aux = self.onchange_terms(cr, uid, ids, credit_letter_ids,
                            context=context)
        flag = False
        if 'value' in aux and 'hidden_btn_pending' in aux['value']:
            flag = aux['value']['hidden_btn_pending']
        if not flag:
            documents = self.browse(cr, uid, ids, context=context)
            for document in documents:
                if document.state == 'pending':
                    res['hidden_btn_pending'] = False
                elif not approval_ids:
                    res['hidden_btn_pending'] = False
        else:
            res['hidden_btn_pending'] = True
        return {'value': res}

    def onchange_terms_ext(self, cr, uid, ids, credit_letter_ids, approval_ids,
                           context=None):
        result = super(df_treasury_credit_letter_inherit, self).onchange_terms(
                                                              cr, uid, ids,
                                                          credit_letter_ids,
                                                              context=context)

        flag = result['value']['hidden_btn_pending']
        if not flag:
            documents = self.browse(cr, uid, ids, context=context)
            for document in documents:
                if document.state == 'pending':
                    result['value']['hidden_btn_pending'] = False
                elif not approval_ids:
                    result['value']['hidden_btn_pending'] = False
        else:
            result['value']['hidden_btn_pending'] = True
        return result

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        if context is None:
            context = {}

        result = super(df_treasury_credit_letter_inherit, self).\
                                                        _hidden_button_form(
                                                              cr, uid, ids,
                                                              field, arg,
                                                              context=context)
        documents = self.browse(cr, uid, ids, context=context)
        for document in documents:
            if not document.parent_id:
                flag = result[document.id]['hidden_btn_pending']
                if not flag:
                    if document.state == 'pending':
                        result[document.id]['hidden_btn_pending'] = False
                    elif not document.approval_ids:
                        result[document.id]['hidden_btn_pending'] = False
                else:
                    result[document.id]['hidden_btn_pending'] = True
        return result

    def _approval2doc(self, cr, uid, ids, context=None):
        """ return the approval's document approved"""
        result = {}
        for approval in self.pool.get('df.approval.member').browse(cr, uid,
                                                     ids, context=context):
            result[approval.cl_approval_id.id] = True
        return result.keys()

    _columns = {
                'approval_ids':
                    fields.one2many('df.approval.member', 'cl_approval_id',
                                    'Approval Member',
                                    help="People who pass the credit letter"),
                'approved':
                    fields.function(_all_parties_approved,
                                    fnct_search=_all_parties_approved_search,
                                    type='boolean', string='Approved',
                                    method=True,
                                    store={
                                           'df.approval.member':
                                                (_approval2doc, ['approved'],
                                                                        10),
                                           },
                                    invisible=True,
                                    ),
                'hidden_btn_processed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hidden button processed', multi="show_btn_form"),
                'hidden_btn_returned':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button returned", multi="show_btn_form"),
                'hidden_btn_pending':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button pending", multi="show_btn_form"),
                'hidden_btn_pend_signature':
                    fields.function(_hidden_button_form, type='boolean',
                 string="Hidden button pend_signature", multi="show_btn_form"),
    }

    _defaults = {
                'approval_ids': _get_approval_default,
                'approved': False,
    }

df_treasury_credit_letter_inherit()


class df_treasury_effect_inherit(osv.osv):
    _name = 'df.treasury.effect'
    _inherit = 'df.treasury.effect'
    _description = "Effects"

    def _get_approval_default(self, cr, uid, context=None):
        if context is None:
            context = {}
        ov_obj = self.pool.get('df.approval.member.config')
        approval_default_ids = ov_obj.search(cr, uid, [], context=context)
        approval_default_list = []
        for ov in approval_default_ids:
            obj = ov_obj.browse(cr, uid, ov, context=context)
            approval_default_list.append((0, 0, {'ef_approval_id': ov,
                         'member_approve_level': obj.member_approve_level,
                         'member_id': obj.member_id.id,
                         'member_job_id': obj.member_job_id.id,
                         }))
        return approval_default_list

    def _all_parties_approved(self, cr, uid, ids, field_name, args,
                              context=None):
        result = {}
        if context is None:
            context = {}
        for doc in self.browse(cr, uid, ids, context=context):
            rejecteds = [approver.id for approver in doc.approval_ids\
                         if not approver.approved] or []
            result[doc.id] = (len(rejecteds) <= 0)
            if (len(rejecteds) <= 0):
                if doc.type in STATE_TRANSITION_GROUP['group2']:
                    if doc.type in ['be_payment', 'change_letter']:
                        doc.effect_pending()
        return result

    def _all_parties_approved_search(self, cr, uid, obj, name, args,
                                     context=None):
        ids = self._all_parties_approved(cr, uid, self.search(cr, uid, [],
                                                          context=context),
                                         name, args, context=context)
        left, operator, value = args[0]
        if operator == '=':
            operator = '=='
        result = [doc_id for doc_id, is_approved in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and\
                                                operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('is_approved %s value' %\
                                             (operator))] or []
        return [('id', 'in', result)]

    def onchange_pending_button(self, cr, uid, ids, approval_ids,
                                context=None):
        res = {}
        if context is None:
            context = {}
        res['hidden_btn_pending'] = False
        if approval_ids:
            res['hidden_btn_pending'] = True
        return {'value': res}

    def _hidden_button_form(self, cr, uid, ids, field, arg, context=None):
        if context is None:
            context = {}

        result = super(df_treasury_effect_inherit, self)._hidden_button_form(
                                                              cr, uid, ids,
                                                              field, arg,
                                                              context=context)
        documents = self.browse(cr, uid, ids, context=context)
        for document in documents:
            if document.state == 'pend_signature':
                result[document.id]['hidden_btn_pending'] = True
                if not document.approval_ids:
                    result[document.id]['hidden_btn_pending'] = False
        return result

    def _approval2doc(self, cr, uid, ids, context=None):
        """ return the approval's document approved"""
        result = {}
        for approval in self.pool.get('df.approval.member').browse(cr, uid,
                                                     ids, context=context):
            result[approval.ef_approval_id.id] = True
        return result.keys()

    _columns = {
                'approval_ids':
                    fields.one2many('df.approval.member', 'ef_approval_id',
                                    'Approval Member',
                                    help="People who pass the effect"),
                'approved':
                    fields.function(_all_parties_approved,
                                    fnct_search=_all_parties_approved_search,
                                    type='boolean', string='Approved',
                                    method=True,
                                    store={
                                           'df.approval.member':
                                                (_approval2doc, ['approved'],
                                                                        10),
                                           },
                                    invisible=True,
                                    ),
                'hidden_btn_processed':
                    fields.function(_hidden_button_form, type='boolean',
                      string='Hidden button processed', multi="show_btn_form"),
            'hidden_btn_returned':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button returned", multi="show_btn_form"),
            'hidden_btn_confirmed':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button confirmed", multi="show_btn_form"),
            'hidden_btn_pending':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button pending", multi="show_btn_form"),
            'hidden_btn_expired':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button expired", multi="show_btn_form"),
            'hidden_btn_cancelled':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button cancelled", multi="show_btn_form"),
            'hidden_btn_annulled':
                    fields.function(_hidden_button_form, type='boolean',
                      string="Hidden button annulled", multi="show_btn_form"),
            'hidden_btn_pend_signature':
                fields.function(_hidden_button_form, type='boolean',
                 string="Hidden button pend_signature", multi="show_btn_form"),
    }

    _defaults = {
                'approval_ids': _get_approval_default,
                'approved': False,
    }

df_treasury_effect_inherit()


class df_approval_member_config(osv.osv):
    _name = 'df.approval.member.config'
    _description = ''
    _rec_name = 'member_approve_level'

    def onchange_member_user(self, cr, uid, _, approve_user_id,
                             cargo_name, context=None):
        """
            :param self: The object pointer
            :param cr: the current row, from the database cursor,
            :param uid: the current user,
            :param _: List of IDs,
            :approve_user_id : ID of the employee selected,
            :param context: A standard dictionary for contextual values
        """
        cargo_employee_id = False
        if approve_user_id:
            approve_user = self.pool.get('hr.employee').browse(cr, uid,
                                                               approve_user_id,
                                                               context=context)
            if approve_user and approve_user.job_id:
                cargo_employee_id = approve_user.job_id.id

        domain = cargo_name and [('job_id', '=', cargo_name)] or []

        return {'value': {'member_job_id': cargo_employee_id},
                'domain': {'member_id': domain}}

    def onchange_member_job(self, cr, uid, ids, approve_user_id='',
                            cargo_employee_id='', context=None):
        approve_user_id = False
        if cargo_employee_id:
            cargo_employee = self.pool.get('hr.job').browse(cr, uid,
                                                            cargo_employee_id,
                                                            context=context)
            approve_users = [e.id for e in cargo_employee.employee_ids]
            approve_user_id = approve_users and approve_users[0] or False

        domain = \
            cargo_employee_id and [('job_id', '=', cargo_employee_id)] or []
        return {'value': {'member_id': approve_user_id},
                                        'domain': {'member_id': domain}}

    def _check_unique_member_id(self, cr, uid, ids,
                                            context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        var = self.search(cr, uid, [('member_id.id', '=', obj.member_id.id),
                                ('member_job_id', '=', obj.member_job_id.id),
                                ('id', '!=', ids[0])])
        if var:
            return False
        return True

    _columns = {
        'member_approve_level': fields.integer('Approve Level', required=True),
        'member_id': fields.many2one('hr.employee', 'Member', required=True,
                                     help="Person who approves"),
        'member_job_id': fields.related('member_id', 'job_id', type='many2one',
                                        relation='hr.job', string='Job',
                                        help="Department of person"),
    }

    _defaults = {
                  'member_approve_level': 1,
    }

    _constraints = [
                    (_check_unique_member_id,
                    'The member must be unique per job!',
                    ['member_id']),
    ]

df_approval_member_config()


class df_approval_member(osv.osv):
    _name = 'df.approval.member'
    _inherit = 'df.approval.member.config'
    _description = ''
    _rec_name = 'document'

    def approve(self, cr, uid, ids, context=None):

        if context is None:
            context = {}
        context.update({'active_ids': ids})
        # obtain the view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_treasury_approval',
                                   'df_document_approval_member_wizard_view')
        value = {}
        # retrieve the associated view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # creating the respectie action wizard that must be launched
        for case in self.browse(cr, uid, ids):
            if case.df_approval_id:
                context.update({'active_id': case.id,
                                'type': case.df_approval_id.type,
                                'nature': case.df_approval_id.nature
                                })
            elif case.cl_approval_id:
                context.update({'active_id': case.id,
                                'type': case.cl_approval_id.type,
                                'nature': case.cl_approval_id.nature
                                })
            elif case.ef_approval_id:
                context.update({'active_id': case.id,
                                'type': case.ef_approval_id.type,
                                'nature': case.ef_approval_id.nature
                                })
            value = {
                    'name': _('Approve Document'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': 'df.approval.member.wizard',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'nodestroy': True
                    }
        return value

    def _check_unique_member_id(self, cr, uid, ids,
                                               context=None):
        local = self.browse(cr, uid, ids[0], context=context)
        if local.df_approval_id:
            var = self.search(cr, uid, [('member_id', '=', local.member_id.id),
                            ('member_job_id', '=', local.member_job_id.id),
                            ('df_approval_id', '=', local.df_approval_id.id),
                            ('id', '!=', local.id)], context=None)
        elif local.cl_approval_id:
            var = self.search(cr, uid, [('member_id', '=', local.member_id.id),
                            ('member_job_id', '=', local.member_job_id.id),
                            ('cl_approval_id', '=', local.cl_approval_id.id),
                            ('id', '!=', local.id)], context=None)
        elif local.ef_approval_id:
            var = self.search(cr, uid, [('member_id', '=', local.member_id.id),
                            ('member_job_id', '=', local.member_job_id.id),
                            ('ef_approval_id', '=', local.ef_approval_id.id),
                            ('id', '!=', local.id)], context=None)
        if var:
            return False
        return True

    def _function_(self, cr, uid, ids, field_name, args,
                             context=None):
        if context is None:
            context = {}
        res = {}
        result = {'document': ' ', 'company_bank_account': ' ',
                  'emission_date': ' ', 'partner': ' ',
                  'amount': 0.00
                  }
        pool_cb = self.pool.get('res.partner.bank')
        pool_partner = self.pool.get('res.partner')
        pool_df = self.pool.get('df.finance.document')
        ids_df = pool_df.search(cr, uid, [('approval_ids', '!=', False),
                                          ('approved', '=', False),
                                          ('state', 'in', ['pend_signature'])],
                             context=context)
        pool_cl = self.pool.get('df.treasury.credit.letter')
        ids_cl = pool_cl.search(cr, uid, [('approval_ids', '!=', False),
                                          ('approved', '=', False),
                                          ('state', 'in', ['pend_signature'])],
                             context=context)
        pool_ef = self.pool.get('df.treasury.effect')
        ids_ef = pool_ef.search(cr, uid, [('approval_ids', '!=', False),
                                          ('approved', '=', False),
                                          ('state', 'in', ['pend_signature'])],
                             context=context)
        objs = self.browse(cr, uid, ids, context=context)
        for obj in objs:
            for id_ in ids_df:
                if obj.df_approval_id and obj.df_approval_id.id == id_:
                    result['document'] = pool_df.name_get(cr, uid, id_,
                                                 context=context)[0][1]
                    doc = pool_df.browse(cr, uid, id_, context=context)
                    cb_id = doc.company_bank_account_id.id
                    result['company_bank_account'] = pool_cb.name_get(cr, uid,
                                              [cb_id], context=context)[0][1]
                    result['emission_date'] = doc.emission_date
                    result['partner'] = pool_partner.name_get(cr, uid,
                                                      [doc.partner_id.id],
                                                      context=context)[0][1]
                    result['amount'] = doc.amount

            for id_ in ids_cl:
                if obj.cl_approval_id and obj.cl_approval_id.id == id_:
                    result['document'] = pool_cl.name_get(cr, uid, id_,
                                                 context=context)[0][1]
                    cl = pool_cl.browse(cr, uid, id_, context=context)
                    cb_id = cl.company_bank_account_id.id
                    result['company_bank_account'] = pool_cb.name_get(cr, uid,
                                              [cb_id], context=context)[0][1]
                    result['emission_date'] = cl.emission_date
                    result['partner'] = pool_partner.name_get(cr, uid,
                                                      [cl.partner_id.id],
                                                      context=context)[0][1]
                    result['amount'] = cl.amount
            for id_ in ids_ef:
                if obj.ef_approval_id and obj.ef_approval_id.id == id_:
                    result['document'] = pool_ef.name_get(cr, uid, id_,
                                                 context=context)[0][1]
                    ef = pool_cl.browse(cr, uid, id_, context=context)
                    cb_id = ef.company_bank_account_id.id
                    result['company_bank_account'] = pool_cb.name_get(cr, uid,
                                              [cb_id], context=context)[0][1]
                    result['emission_date'] = ef.emission_date
                    result['partner'] = pool_partner.name_get(cr, uid,
                                                      [ef.partner_id.id],
                                                      context=context)[0][1]
                    result['amount'] = ef.amount
            res[obj.id] = result
        return res

    _columns = {
        'approved':
            fields.boolean('Approved', required=True),
        'reviewed':
            fields.boolean('Reviewed', requiered=True),
        'df_approval_id':
            fields.many2one('df.finance.document', 'Finance Document'),
        'cl_approval_id':
            fields.many2one('df.treasury.credit.letter', 'Credit letter'),
        'ef_approval_id':
            fields.many2one('df.treasury.effect', 'Effects'),
        'document':
            fields.char('document', size=120),
        'company_bank_account':
            fields.function(_function_, method=True,
                                    type='char', string='Bank account',
                                    store=False, multi="function"),
        'emission_date':
            fields.function(_function_, method=True,
                                    type='char', string='Emission Date',
                                    store=False, multi="function"),
        'partner':
            fields.function(_function_, method=True,
                                    type='char', string='Partner',
                                    store=False, multi="function"),
        'amount':
            fields.function(_function_, method=True,
                                    type='float', string='Amount',
                                    store=False, multi="function"),
    }

    _defaults = {
    }

    _constraints = [
                    (_check_unique_member_id,
                    'The member must be unique per document.',
                    ['member_id']),
    ]

    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        id_new = super(df_approval_member, self).create(cr, uid, vals,
                                                            context=context)
        res = self._function_(cr, uid, [id_new], [], None,
                                           context=context)
        vals['document'] = res[id_new]['document']
        return self.write(cr, uid, [id_new], vals, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if vals.get('approved', False):
            vals['reviewed'] = True
        return super(df_approval_member, self).write(cr, uid, ids, vals,
                                                              context=context)

df_approval_member()
