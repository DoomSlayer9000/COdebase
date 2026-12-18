# -*- coding: utf-8 -*-

import time, os
from osv import osv, fields
from tools.translate import _
from openerp.addons.df_approval_committee.df_approval_committee import _document_type_get

class df_approval_committee_approve_agr_wzd(osv.TransientModel):
    _name = 'df.approval.committee.agreement.approve.wizard'
    _description = 'Approve Approval Committee Agreement'

    def action_cancel(self, cr, uid, ids, context=None):
        """
        Closes Approve Approval Comittee Agreement Contract form
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of Proform to Partner's IDs
        @param context: A standard dictionary for contextual values

        """
        return {'type': 'ir.actions.act_window_close'}

    def action_apply(self, cr, uid, ids, context=None):
        """
        This Approve and Review a Proform Contract
        @param ids: ids of the Proform to approve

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
        
        
        hist_tmpl_acceced = _("The approval committee agreement '%s' has been acceced for reviewed by: %s.")
        hist_tmpl_reviewed = _("The approval committee agreement '%s' has been reviewed by: %s.")
        hist_tmpl_approved = _("The approval committee agreement '%s' has been approved by: %s.")
        
        approves = self.pool.get('df.approval.committee.agreement.approve')
        models_data = self.pool.get('ir.model.data')

        agreement_approve = approves.browse(cr, uid, record_id, context=context)
        
        for this in self.browse(cr, uid, ids, context=context):
            hist_msg_key = 'Acceced for Reviewed'
            hist_msg_dtls = hist_tmpl_acceced % (agreement_approve.agreement_number, user_name)
            vals = {
                'reviewed': this.reviewed,
                'approved': this.approved,
                'commend': this.commend
            }
            if (this.reviewed):
                vals.update({'reviewed_date': time.strftime('%Y-%m-%d %H:%M:%S')})
                hist_msg_key = 'Reviewed'
                hist_msg_dtls = hist_tmpl_reviewed % (agreement_approve.agreement_number, user_name)
            if (this.approved):
                vals.update({'approved_date': time.strftime('%Y-%m-%d %H:%M:%S')})
                hist_msg_key = 'Approved'
                hist_msg_dtls = hist_tmpl_approved % (agreement_approve.agreement_number, user_name)
                
            agreement_approve.write(vals, context=context)
            
#            agreement_approve.approved_agreement.history(cr, uid, [agreement_approve.approve_agreement], _(hist_msg_key), details=hist_msg_dtls, context=context)
#            if agreement_approve.approved_act_responsible_id:
#                msg_ids = [ x.id for x in agreement_approve.approved_agreement.message_ids]
#                self.pool.get('mailgate.message').write(cr, uid, msg_ids, {
#                        'approved_act_responsible_id': agreement_approve.approved_act_responsible_id.id
#                    }, context=context)
            #agreement_approve.approve_lead.log(cr, uid, agreement_approve.approved_agreement.id, hist_msg_dtls)

        return {'type': 'ir.actions.act_window_close'}

    _columns = {
        'act_year': fields.integer('Act Year', readonly=True),
        'act_number': fields.integer('Act Number', readonly=True),
        'agreement_number': fields.integer('Agreement Number', readonly=True),
        'act_responsible_id': fields.many2one('hr.employee', 'Responsible', readonly=True),
        'related_document_type': fields.selection(_document_type_get, "Document Type", readonly=True),
        'related_document_id': fields.char('Approval Document', size=64, readonly=True),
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
        agreement_approve_obj = self.pool.get('df.approval.committee.agreement.approve')
        data = context and context.get('active_ids', []) or []
        res = super(df_approval_committee_approve_agr_wzd, self).default_get(cr, uid, fields, context=context)
        for agreement_approve in agreement_approve_obj.browse(cr, uid, data, context=context):
#            if 'rel_agreement_name' in fields:
#                res.update({'rel_lead_name': agreement_approve.rel_agreement_name})
            if 'act_year' in fields:
                res.update({'act_year': agreement_approve.act_year})
            if 'act_number' in fields:
                res.update({'act_number': agreement_approve.act_number})
            if 'agreement_number' in fields:
                res.update({'agreement_number': agreement_approve.agreement_number})
            if 'act_responsible_id' in fields:
                res.update({'act_responsible_id': agreement_approve.act_responsible_id.id or False})
            if 'related_document_type' in fields:
                res.update({'related_document_type': agreement_approve.related_document_type})
            if 'related_document_id' in fields:
                res.update({'related_document_id': agreement_approve.related_document_id})
#            if 'rel_lead_employee' in fields:
#                res.update({'rel_lead_employee': lead_approve.rel_lead_employee.id or False})
            if 'reviewed' in fields:
                res.update({'reviewed': agreement_approve.reviewed})
            if 'reviewed_date' in fields:
                res.update({'reviewed_date': agreement_approve.reviewed_date})
            if 'approved' in fields:
                res.update({'approved': agreement_approve.approved})
            if 'approved_date' in fields:
                res.update({'approved_date': agreement_approve.approved_date})
            if 'commend' in fields:
                res.update({'commend': agreement_approve.commend})
        return res

df_approval_committee_approve_agr_wzd()
