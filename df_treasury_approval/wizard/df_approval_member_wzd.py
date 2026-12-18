# -*- coding: utf-8 -*-

import time
from osv import osv, fields
from tools.translate import _


class df_approval_member_wzd(osv.TransientModel):
    _name = 'df.approval.member.wizard'
    _description = 'Approve Document'

    def action_cancel(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}

    def action_apply(self, cr, uid, ids, context=None):
        if context is None:
            context = {}

        record_id = context and context.get('active_id') or False
        if not record_id:
            return {'type': 'ir.actions.act_window_close'}

        approve_pool = self.pool.get('df.approval.member')

        approve = approve_pool.browse(cr, uid, record_id, context=context)

        for this in self.browse(cr, uid, ids, context=context):
            vals = {
                'document': approve.document,
                'reviewed': this.reviewed,
                'approved': this.approved,
            }

            approve.write(vals, context=context)

        return {'type': 'ir.actions.act_window_close'}

    _columns = {
        'document': fields.char('Document', size=64, readonly=True,
                                help="Document to approve"),
        'note': fields.text('Notes', help="Note of the document"),
        'approved': fields.boolean('Approved', required=True),
        'reviewed': fields.boolean('Reviewed', requiered=True),
    }

    def default_get(self, cr, uid, fields, context=None):

        approve_member_obj = self.pool.get('df.approval.member')
        data = context and context.get('active_ids', []) or []
        res = super(df_approval_member_wzd, self).default_get(cr, uid, fields,
                                                              context=context)
        for approve_member in approve_member_obj.browse(cr, uid, data,
                                                       context=context):
            if 'document' in fields:
                res.update({'document': approve_member.document})
            if 'note' in fields:
                note = ' '
                if approve_member.df_approval_id:
                    note = approve_member.df_approval_id.description
                elif approve_member.cl_approval_id:
                    note = approve_member.cl_approval_id.description
                elif approve_member.ef_approval_id:
                    note = approve_member.ef_approval_id.description
                res.update({'note': note})
            if 'reviewed' in fields:
                res.update({'reviewed': approve_member.reviewed})
            if 'approved' in fields:
                res.update({'approved': approve_member.approved})
        return res

df_approval_member_wzd()
