import time
from osv import osv, fields
from tools.translate import _


class df_approval_committee_agreement_wzd(osv.TransientModel):
    _name = 'df.approval.committee.agreement.wizard'
    _description = 'Approval Committee Act'

    def action_cancel(self, cr, uid, ids, context=None):
        return {'type': 'ir.actions.act_window_close'}

    _columns = {
        'act_year': fields.integer('Act Year', readonly=True),
        'act_number': fields.integer('Act Number', readonly=True),
        'number_': fields.integer('Agreement Number', readonly=True),
        'approved': fields.boolean('Approved', readonly=True),
        'approved_level': fields.integer('Approved Level', readonly=True),
        'dictamen': fields.text('Opinion', readonly=True),
    }
    
    def default_get(self, cr, uid, fields, context=None):

        agreement_obj = self.pool.get('df.approval.committee.agreement')
        data = context and context.get('active_ids', []) or []
        res = super(df_approval_committee_agreement_wzd, self).default_get(cr, uid, fields, context=context)
        for agree in agreement_obj.browse(cr, uid, data, context=context):
            if 'act_year' in fields:
                res.update({'act_year': agree.act_year or False})
            if 'act_number' in fields:
                res.update({'act_number': agree.act_number})
            if 'number_' in fields:
                res.update({'number_': agree.number_})
            if 'approved' in fields:
                res.update({'approved': agree.approved})
            if 'approved_level' in fields:
                res.update({'approved_level': agree.approved_level or 0})
            if 'dictamen' in fields:
                res.update({'dictamen': agree.dictamen})
        return res

df_approval_committee_agreement_wzd()
