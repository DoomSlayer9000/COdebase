'''
Created on July 10, 2012

@author: soporte
'''
import time

from osv import osv, fields
from tools.translate import _

from ..df_internal_control_base.df_upper_tools import upper

ANNUAL_FREQUENCY_SEG = 316000000


class df_internal_control_risk(osv.osv):
    """Risk"""
    _name = 'df.internal.control.risk'
    _inherit = 'df.internal.control.risk'
    _description = 'Risk'

    def _function_get_subprocess_ids(self, cr, uid, ids, field_name, arg, context=None):
        res = {}
        reads = self.read(cr, uid, ids, ['organizational_unit_ids'], context=context)
        unit_subprocess_obj = self.pool.get('df.internal.control.unit.subprocess.responsible')
        subprocess_obj = self.pool.get('df.internal.control.subprocess')

        for read in reads:
            org_unit_ids = read['organizational_unit_ids']
            unit_subprocess_ids = unit_subprocess_obj.\
                    search(cr, uid, [('organizational_unit_id', 'in', org_unit_ids)])
            subprocess_ids = subprocess_obj.search(cr, uid,
                                   [('unit_subprocess_responsible_ids', 'in', unit_subprocess_ids)])
            res[read['id']] = str(subprocess_ids)
        return res

    _columns = {
        'annual_frequency':
            fields.integer('Annual Frequency', False),
        'estimated_loss':
            fields.float('Estimated Loss', False, required=True),
        'expected_loss':
            fields.float('Expected Loss', False, readonly=True),
        'source_risk':
            fields.text('Source of Risk', required=True),
        'indiscipline':
            fields.boolean('Illegality'),
        'type_risk_id':
            fields.many2one('df.internal.control.assessment.type.risk', 'Type of Risk', required=True),
        'priority_level_id':
            fields.many2one('df.internal.control.assessment.priority.level', 'Priority Level',
                             readonly=True),
        'frequency_id':
            fields.many2one('df.internal.control.assessment.frequency', 'Frequency', required=True),
        'impact_id':
            fields.many2one('df.internal.control.assessment.impact', 'Impact', required=True),
        'level_detection_id':
            fields.many2one('df.internal.control.assessment.level.detection', 'Level of detection',
                            required=True),
        'prevention_plan_ids':
            fields.one2many('df.internal.control.prevention.plan', 'risk_id', 'Prevention Plans'),
        'organizational_unit_ids':
            fields.one2many('df.internal.control.organizational.unit', 'risk_id', 'Organizationals Units'),
        'subprocess_ids':
            fields.many2many('df.internal.control.subprocess', 'df_internal_control_subprocess_risk_rel',
                             'risk_id', 'subprocess_id', 'Subprocesses'),
        'activity_ids':
            fields.many2many('df.internal.control.activity', 'df_internal_control_activity_risk_rel',
                             'risk_id', 'activity_id', 'Activities',
                             domain="[('subprocess_id', '=', subprocess_ids[0][2])]"),
        'operation_ids':
            fields.many2many('df.internal.control.operation', 'df_internal_control_operation_risk_rel',
                             'risk_id', 'operation_id', 'Operations',
                             domain="[('activity_id', '=', activity_ids[0][2])]"),
        'objectivespecific_ids':
            fields.many2many('df.internal.control.objectivespecific',
                             'df_internal_control_objectivespecific_risk_rel',
                             'risk_id', 'objectivespecific_id', 'Specific Objectives',
                             domain="[('subprocess_id', '=', subprocess_ids[0][2])]"),
        'possiblenemanif_ids':
            fields.many2many('df.internal.control.possiblenemanif',
                             'df_internal_control_possiblenemanif_risk_rel',
                             'risk_id', 'possiblenemanif_id', 'Possibles Negatives Manifestations'),
        'historical':
            fields.boolean('Historical'),
        'date':
            fields.date('Identify Date', select=True, required=True),
        'subprocess_domains':
            fields.function(_function_get_subprocess_ids, string='Subprocess Domains', type='char'),
    }

    _defaults = {
        'type_risk_id': lambda self, cr, uid, context:
            self._object_id_default_get(cr, uid,
                                        'df.internal.control.assessment.type.risk', context=context),
        'priority_level_id': lambda self, cr, uid, context:
            self._object_id_default_get(cr, uid,
                                        'df.internal.control.assessment.priority.level', context=context),
        'frequency_id': lambda self, cr, uid, context:
            self._object_id_default_get(cr, uid,
                                        'df.internal.control.assessment.frequency', context=context),
        'level_detection_id': lambda self, cr, uid, context:
            self._object_id_default_get(cr, uid,
                                        'df.internal.control.assessment.level.detection', context=context),
        'impact_id': lambda self, cr, uid, context:
            self._object_id_default_get(cr, uid,
                                        'df.internal.control.assessment.impact', context=context),
        'annual_frequency': 1,
        'historical': False,
        'date': lambda *a: time.strftime('%Y-%m-%d'),
        'subprocess_domains': lambda *a: '[]'
    }

    def _move_to_historical(self, cr, uid, move_ids=[], context=None):
        self.write(cr, uid, move_ids, {'historical': True}, context)

    def _check_subprocess_by_organizational_unit(self, cr, uid, ids):
        flag = True
        for risk_id in self.browse(cr, uid, ids):
            for it in risk_id.subprocess_ids:
                print it
                list_unit_ids = [iter.organizational_unit_id
                                for iter in it.unit_subprocess_responsible_ids]
                print list_unit_ids
                print risk_id.organizational_unit_ids
                for units in list_unit_ids:
                    if not units in risk_id.organizational_unit_ids:
                        flag = False
                        break
        return flag

    _sql_constraints = [('name_uniq', 'unique(name)', 'The name of the risk must be unique !')]

    _constraints = [(_check_subprocess_by_organizational_unit,
                     'There are subprocesses that not belong to this organizational unit', []),
                    (upper._check_unique_insesitive, 'The name of the risk must be unique !', ['name'])
                    ]

    def onchange_subprocess_domain(self, cr, uid, ids, organizational_unit_ids, context=None):
        values = {}
        if organizational_unit_ids[0][2]:
            unit_subprocess_obj = self.pool.get('df.internal.control.unit.subprocess.responsible')
            subprocess_obj = self.pool.get('df.internal.control.subprocess')
            unit_subprocess_ids = unit_subprocess_obj.\
                    search(cr, uid, [('organizational_unit_id', 'in', organizational_unit_ids[0][2])])
            subprocess_ids = subprocess_obj.search(cr, uid,
                                   [('unit_subprocess_responsible_ids', 'in', unit_subprocess_ids)])
            values = {
                'value': {
                    'subprocess_domains': str(subprocess_ids)
                }
            }
        return values

    def _object_id_default_get(self, cr, uid, str_object=False, context=None):
        if not context:
            context = {}

        obj = self.pool.get(str_object)
        ids = obj.search(cr, uid, [('index', '=', 1)], context=context)

        if not ids:
            return uid
        return ids[0]

    def onchange_priotity_level_id(self, cr, uid, ids, frecuency_id, impact_id,
                                   level_detection_id, context=None):
        frequency = self.pool.get('df.internal.control.assessment.frequency').\
                            browse(cr, uid, frecuency_id).value
        impact = self.pool.get('df.internal.control.assessment.impact').\
                            browse(cr, uid, impact_id).value
        level_detection = self.pool.get('df.internal.control.assessment.level.detection').\
                            browse(cr, uid, level_detection_id).value

        priority_level = frequency * impact * level_detection
        priority_id = self.pool.get('df.internal.control.assessment.priority.level').\
                    search(cr, uid, [('value_lower_rank', '<=', priority_level),
                                     ('value_high_rank', '>=', priority_level)])

        return {'value': {'priority_level_id': priority_id[0]}}

    def onchange_expected_loss(self, cr, uid, ids, annual_frequency, estimated_loss, context=None):
        if annual_frequency > ANNUAL_FREQUENCY_SEG:
            return {
                    'value': {
                          'annual_frequency': 0
                    },
                    'warning': {
                           'title': _('Attention'),
                           'message': _("The annual frequency must be between 0 and 316000000")
                    }
            }
        return {'value': {'expected_loss': annual_frequency * estimated_loss}}

df_internal_control_risk()
