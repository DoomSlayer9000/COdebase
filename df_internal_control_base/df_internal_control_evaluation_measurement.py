'''
Created on July 10, 2012

@author: soporte
'''
from osv import osv, fields
from tools.translate import _


class df_internal_control_evaluation_measurement(osv.osv):
    """Evaluation Measurement"""

    _name = 'df.internal.control.evaluation.measurement'
    _description = 'Evaluation Measurement'

    def _function_get_values(self, cr, uid, ids, name, args, context=None):
        if not len(ids):
            return {}

        res = {}
        name_str = ''
        reads = self.read(cr, uid, ids, ['measurement_name', 'state'])
        for read in reads:
            if read['state'] == 'draft':
                name_str = (_("Measurement - %s ") + _("(New)")) \
                            % (read['measurement_name'],)
            elif read['state'] == 'open':
                name_str = (_("Measurement - %s ") + _("(In process)")) \
                            % (read['measurement_name'],)
            elif read['state'] == 'close':
                name_str = (_("Measurement - %s ") + _("(Complete)")) \
                            % (read['measurement_name'],)
            elif read['state'] == 'cancel':
                name_str = (_("Measurement - %s ") + _("(Failed)")) \
                            % (read['measurement_name'],)
            elif read['state'] == 'hang':
                name_str = (_("Measurement - %s ") + _("(Hanging)")) \
                            % (read['measurement_name'],)
            else:
                name_str = (_("Measurement - %s ") + _("(In revision)")) \
                            % (read['measurement_name'],)

            res[read['id']] = name_str
        return res

    _columns = {
        'state':
             fields.selection([('draft', 'New'), ('open', 'In process'),
                               ('back_to', 'In revision'), ('close', 'Complete'),
                               ('cancel', 'Failed'), ('hang', 'Hanging')],
                              'State', readonly=True,
                              help='When the evaluation measurement is created the state is draft.\
                                    It is opened by the user, the state is In process.\
                                    If the evaluation measurement is close, the state is complete.\
                                    If is cancel, the state is failed'),
        'revision_comment_ids':
            fields.one2many('df.internal.control.revision.comment',
                            'evaluation_measurement_id', 'Revision Comment',
                            states={
                                'draft': [('readonly', True)],
                                'close': [('readonly', True)],
                                'cancel': [('readonly', True)],
                                'back_to': [('readonly', True)],
                                'hang': [('readonly', True)]
                            }),
        'type_rule_evaluation_id':
            fields.many2one('df.internal.control.type.rule.evaluation',
                            'Type of Rule Evaluation', readonly=True),
        'measurement_name':
            fields.char("Measurement", size=200, readonly=True),
        'name':
            fields.function(_function_get_values,
                            string='Evaluation Measurement', type='char'),
    }

    _defaults = {
            'state': lambda *a: 'draft',
    }

    def evaluation_measurement_draft(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'draft'})
        return True

    def evaluation_measurement_back_to(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'back_to'})
        return True

    def evaluation_measurement_open(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'open'})
        return True

    def evaluation_measurement_close(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'close'})
        return True

    def evaluation_measurement_cancel(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'cancel'})
        return True

    def evaluation_measurement_hang(self, cr, uid, ids, context=None):
        self.write(cr, uid, ids, {'state': 'hang'})
        return True

df_internal_control_evaluation_measurement()
