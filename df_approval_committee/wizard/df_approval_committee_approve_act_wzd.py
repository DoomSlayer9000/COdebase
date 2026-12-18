# -*- coding: utf-8 -*-

import time
from osv import osv, fields
from tools.translate import _


class df_approval_committee_approve_act_wzd(osv.TransientModel):
    _name = 'df.approval.committee.act.approve.wizard'
    _description = 'Approve Approval Committee Act'

    def action_cancel(self, cr, uid, ids, context=None):
        """
        Closes Approve Approval Comittee Act Contract form
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of Lead to Partner's IDs
        @param context: A standard dictionary for contextual values

        """
        return {'type': 'ir.actions.act_window_close'}

    def action_apply(self, cr, uid, ids, context=None):
        """
        This Approve and Review a Lead Contract
        @param ids: ids of the leads to approve

        @return : View dictionary opening the Opportunity form view
        """
        record_id = context and context.get('active_id') or False
        if not record_id:
            return {'type': 'ir.actions.act_window_close'}

        user_name = ''
        # Get current User
        user_ids = self.pool.get('resource.resource').search(cr, uid, [('user_id', '=', uid)], context=context)
        user_ids = self.pool.get('hr.employee').search(cr, uid, [('resource_id', 'in', user_ids)], context=context)
        user_ids = self.pool.get('hr.employee').browse(cr, uid, user_ids, context=context)
        if user_ids and isinstance(user_ids, list) and len(user_ids) > 0:
            user_name = user_ids[0].resource_id.name
        
        
        hist_tmpl_acceced = _("The approval committee act '%s' has been acceced for reviewed by: %s.")
        hist_tmpl_reviewed = _("The approval committee act '%s' has been reviewed by: %s.")
        hist_tmpl_approved = _("The approval committee act '%s' has been approved by: %s.")
        
        approves = self.pool.get('df.approval.committee.act.approve')
        models_data = self.pool.get('ir.model.data')

        act_approve = approves.browse(cr, uid, record_id, context=context)
        
        for this in self.browse(cr, uid, ids, context=context):
            hist_msg_key = 'Acceced for Reviewed'
            hist_msg_dtls = hist_tmpl_acceced % (act_approve.act_number, user_name)
            vals = {
                'act_id': act_approve.act_id.id,
                'act_responsible_id': act_approve.act_responsible_id.id,
                'reviewed': this.reviewed,
                'approved': this.approved,
                'commend': this.commend
            }
            if (this.reviewed):
                vals.update({'reviewed_date': time.strftime('%Y-%m-%d %H:%M:%S')})
                hist_msg_key = 'Reviewed'
                hist_msg_dtls = hist_tmpl_reviewed % (act_approve.act_number, user_name)
            if (this.approved):
                vals.update({'approved_date': time.strftime('%Y-%m-%d %H:%M:%S')})
                hist_msg_key = 'Approved'
                hist_msg_dtls = hist_tmpl_approved % (act_approve.act_number, user_name)
                
            act_approve.write(vals, context=context)
            
#            act_approve.approved_act.history(cr, uid, [act_approve.approve_act], _(hist_msg_key), details=hist_msg_dtls, context=context)
#            if act_approve.approved_act.act_responsible_id:
#                msg_ids = [ x.id for x in act_approve.approved_act.message_ids]
#                self.pool.get('mailgate.message').write(cr, uid, msg_ids, {
#                        'act_responsible_id': act_approve.approved_act.act_responsible_id.id
#                    }, context=context)
            # lead_approve.approve_lead.log(cr, uid, lead_approve.approve_lead.id, hist_msg_dtls)

        return {'type': 'ir.actions.act_window_close'}
    
               

    _columns = {
        # act related fields
        'approved_act': fields.many2one('df.approval.committee.act', 'Act', readonly=True),
        'act_year': fields.integer('Act Year', readonly=True),
        'act_number': fields.integer('Act Number', readonly=True),
        'act_responsible_id': fields.many2one('hr.employee', 'Responsible', readonly=True),
        'approved': fields.boolean('Approved', required=True),
        'approved_date': fields.date('Approved Date', readonly=True),
        'reviewed': fields.boolean('Reviewed', requiered=True),
        'reviewed_date': fields.date('Reviewed Date', readonly=True),
        'commend': fields.text('Commend'),
    }
    
    def onchange_reviewed(self, cr, uid, ids, reviewed, approved):      
        if not reviewed:
            return {'value': {'approved': False}}
    
    def onchange_approved(self, cr, uid, ids, reviewed, approved):
        if approved:
            return {'value': {'reviewed': True}}
    
    def default_get(self, cr, uid, fields, context=None):
        """
        This function gets default values
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: List of fields for default value
        @param context: A standard dictionary for contextual values

        @return : default values of fields.
        """
        act_approve_obj = self.pool.get('df.approval.committee.act.approve')
        data = context and context.get('active_ids', []) or []
        res = super(df_approval_committee_approve_act_wzd, self).default_get(cr, uid, fields, context=context)
        for act_approve in act_approve_obj.browse(cr, uid, data, context=context):
#            if 'rel_act_name' in fields:
#                res.update({'rel_lead_name': act_approve.rel_act_name})
            if 'act_id' in fields:
                res.update({'act_id': act_approve.act_id.id or False})
            if 'act_year' in fields:
                res.update({'act_year': act_approve.act_year})
            if 'act_number' in fields:
                res.update({'act_number': act_approve.act_number})
            if 'act_responsible_id' in fields:
                res.update({'act_responsible_id': act_approve.act_responsible_id.id or False})
#            if 'rel_lead_employee' in fields:
#                res.update({'rel_lead_employee': lead_approve.rel_lead_employee.id or False})
            if 'reviewed' in fields:
                res.update({'reviewed': act_approve.reviewed})
            if 'reviewed_date' in fields:
                res.update({'reviewed_date': act_approve.reviewed_date})
            if 'approved' in fields:
                res.update({'approved': act_approve.approved})
            if 'approved_date' in fields:
                res.update({'approved_date': act_approve.approved_date})
            if 'commend' in fields:
                res.update({'commend': act_approve.commend})
        return res

df_approval_committee_approve_act_wzd()
