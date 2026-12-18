'''
Created on July 10, 2012

@author: soporte
'''
import time

from osv import osv, fields
from tools.translate import _


class df_internal_control_revision_comment(osv.osv):
    """Revision Comment"""

    _name = 'df.internal.control.revision.comment'
    _description = 'Revision Comment'

    _columns = {
        'comment':
            fields.text('Comment', required=True),
        'date':
            fields.date('Revision Date', select=True, required=True),
        'evaluation_measurement_id':
            fields.many2one('df.internal.control.evaluation.measurement',
                            'Evaluation Measurement', ondelete="cascade"),
        'reviser_id':
            fields.many2one('hr.employee', 'Reviser', required=True,
                             domain="[('user_id.groups_id', 'in', group_id)]"),
        'group_id':
            fields.many2one('res.groups', 'User Group',
                            store=False, readonly=True),

    }

    _defaults = {
        'date':
            lambda *a: time.strftime('%Y-%m-%d'),
        'group_id':
            lambda self, cr, uid, context = None: self._default_get_group_id(cr, uid, context=context),
    }

    def write(self, cr, uid, ids, vals, context=None):
        if not vals.get('evaluation_measurement_id', False):
            perm_read = self.perm_read(cr, uid, ids)
            if perm_read[0].get('create_uid', False):
                create_uid = perm_read[0].get('create_uid')
                if create_uid[0] != uid:
                    raise osv.except_osv(_('Error'), _('You cannot permissions to rewrite this record'))

        return super(df_internal_control_revision_comment, self).\
                        write(cr, uid, ids, vals, context=context)

    def unlink(self, cr, uid, ids, context=None):
        # TODO: process before delete resource
        if len(ids):
            perm_read = self.perm_read(cr, uid, ids)
            if perm_read[0].get('create_uid', False):
                create_uid = perm_read[0].get('create_uid')
                if create_uid[0] != uid:
                    raise osv.except_osv(_('Error'), _('You cannot permissions to delete this record'))

        return super(df_internal_control_revision_comment, self).unlink(cr, uid, ids, context=context)

    def _default_get_group_id(self, cr, uid, context=None):
        if not context:
            context = {}

        ids = self.pool.get('res.groups').search(cr, uid, [('name', '=', 'Manager')])
        if not ids:
            return uid
        return ids[0]

    def _check_date(self, cr, uid, ids):
        check_date = True
        measurement_obj = None

        for revision_id in self.browse(cr, uid, ids):
            eval_obj = revision_id.evaluation_measurement_id
            if eval_obj.type_rule_evaluation_id.index == 2:
                measurement_obj = self.pool.get('df.internal.control.measurement.evaluation.subprocess')
            else:
                measurement_obj = self.pool.get('df.internal.control.measurement.plan')

            measurement_ids = measurement_obj.search(cr, uid,
                                                     [('evaluation_measurement_id.id', '=', eval_obj.id)])

            for measurement_id in measurement_obj.browse(cr, uid, measurement_ids):
                if revision_id.date < measurement_id.date:
                    check_date = False
                    break
        return check_date

    _constraints = [(_check_date, 'Revision Date should not be greater than Compliance Date', ['date'])]

    _sql_constraints = [('coment_uniq',
                         'unique (comment, evaluation_measurement_id)',
                         'The Comment must be unique in the Evaluation Measurement!'),
                        ]

df_internal_control_revision_comment()
