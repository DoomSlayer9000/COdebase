# -*- coding: utf-8 -*-
""" Fixed base_calendar translation reported by Mantis_BT from df_crm module

    @author: peterjunior
"""
from osv import osv
import tools
from tools.translate import _
from openerp.addons.base_calendar import base_calendar


class df_base_calendar_invite_attendee(osv.osv_memory):
    _inherit = "base_calendar.invite.attendee"

    def do_invite(self, cr, uid, ids, context=None):
        """
        Invites attendee for meeting..

        @bug: 5415 Fixed Translation detected from df_crm
        @bug: 5417 Fixed Translation detected from df_crm

        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of base calendar invite attendee’s IDs.
        @param context: A standard dictionary for contextual values
        @return: Dictionary of {}.
        """

        if context is None:
            context = {}

        model = False
        context_id = context and context.get('active_id', False) or False
        if not context or not context.get('model'):
            return {'type': 'ir.actions.act_window_close'}
        else:
            model = context.get('model')

        model_field = context.get('attendee_field', False)
        obj = self.pool.get(model)
        res_obj = obj.browse(cr, uid, context_id, context=context)
        att_obj = self.pool.get('calendar.attendee')
        user_obj = self.pool.get('res.users')
        current_user = user_obj.browse(cr, uid, uid, context=context)
        for datas in self.read(cr, uid, ids, context=context):
            type = datas.get('type')
            vals = []
            mail_to = []
            attendees = []
            ref = {}

            if not model == 'calendar.attendee':
                if context_id:
                    ref = {'ref': '%s,%s' % (model, base_calendar.base_calendar_id2real_id(context_id))}
                else:
                    return {'type': 'ir.actions.act_window_close'}
            if type == 'internal':

                if not datas.get('user_ids'):
                    # @bug: 5419 Mantis_BT Translation Fixed corrected by peterjunior
                    raise osv.except_osv(_('Error!'), _("Please select any User"))
                for user_id in datas.get('user_ids'):
                    user = user_obj.browse(cr, uid, user_id)
                    res = {
                           'user_id': user_id,
                           'email': user.user_email
                           }
                    res.update(ref)
                    vals.append(res)
                    if user.user_email:
                        mail_to.append(user.user_email)

            elif  type == 'external' and datas.get('email'):
                res = {'email': datas['email']}
                res.update(ref)
                vals.append(res)
                mail_to.append(datas['email'])

            elif  type == 'partner':
                add_obj = self.pool.get('res.partner.address')
                for contact in  add_obj.browse(cr, uid, datas['contact_ids']):
                    res = {
                           'partner_address_id': contact.id,
                           'email': contact.email
                           }
                    res.update(ref)
                    vals.append(res)
                    if contact.email:
                        mail_to.append(contact.email)

            for att_val in vals:
                if model == 'calendar.attendee':
                    att = att_obj.browse(cr, uid, context_id)
                    att_val.update({
                        'parent_ids': [(4, att.id)],
                        'ref': att.ref and (att.ref._name + ',' +str(att.ref.id)) or False
                        })

                attendees.append(att_obj.create(cr, uid, att_val))
            if model_field:
                for attendee in attendees:
                    obj.write(cr, uid, res_obj.id, {model_field: [(4, attendee)]})

            if datas.get('send_mail'):
                if not mail_to:
                    name =  map(lambda x: x[1], filter(lambda x: type==x[0], \
                                       self._columns['type'].selection))
                    # @bug: 5415 Mantis_BT Translation Fixed corrected by peterjunior
                    # @bug: 5417 Mantis_BT Translation Fixed corrected by peterjunior
                    raise osv.except_osv(_('Error!'), _("%s must have an email  address to send mail") %(_(name[0])))
                att_obj._send_mail(cr, uid, attendees, mail_to, \
                       email_from = current_user.user_email or tools.config.get('email_from', False))

        return {'type': 'ir.actions.act_window_close'}

df_base_calendar_invite_attendee()
