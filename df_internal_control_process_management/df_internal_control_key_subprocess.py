'''
Created on July 10, 2012

@author: soporte
'''

from lxml import etree

from osv import osv, fields


class df_internal_control_key_subprocess(osv.osv):
    """Key Subprocess"""

    _name = 'df.internal.control.key.subprocess'
    _description = 'Key Subprocess'
    _order = 'key_process_id'

    def _function_result_total(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        reads = self.read(cr, uid, ids, ['key_subprocess_strategic_ids'])
        for read in reads:
            key_subp_stra_ids = read['key_subprocess_strategic_ids']
            key_result_tot = len(key_subp_stra_ids) * 10
            res.append((read['id'], key_result_tot))
        return res

    def _function_get_result_total(self, cr, uid, ids, field_name, arg,
                                                                 context=None):
        res = self._function_result_total(cr, uid, ids, context=context)
        return dict(res)

    def _function_result_sum_impact(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        reads = self.read(cr, uid, ids, ['key_subprocess_strategic_ids'])
        for read in reads:
            key_subp_stra_ids = read['key_subprocess_strategic_ids']
            key_result_sum_impact = 0
            for eval_key_subp_stra in self.pool.\
                get('df.internal.control.key.subprocess.strategic').\
                    browse(cr, uid, key_subp_stra_ids):
                key_result_sum_impact += eval_key_subp_stra.value
            res.append((read['id'], key_result_sum_impact))
        return res

    def _function_get_result_sum_impact(self, cr, uid, ids, field_name, arg,
                                                                 context=None):
        res = self._function_result_sum_impact(cr, uid, ids, context=context)
        return dict(res)

    def _function_result_porcent_impact(self, cr, uid, ids, context=None):
        if not len(ids):
            return []

        res = []
        result_total = self._function_result_total(cr, uid, ids, context=context)
        result_sum = self._function_result_sum_impact(cr, uid, ids, context=context)
        if result_total[0][1]:
            res.append((result_sum[0][0], result_sum[0][1] / result_total[0][1] * 100))
        return res

    def _function_get_result_porcent_impact(self, cr, uid, ids, field_name, arg,
                                                                 context=None):
        res = self._function_result_porcent_impact(cr, uid, ids, context=context)
        return dict(res)

    def _function_get_key_subprocess_value(self, cr, uid, ids, field_name,
                                                             arg, context=None):
        res = {}
        percent_impact = 0.0
        key_process_value_id = self.pool.\
                                get('df.internal.control.key.process.value').\
                                    search(cr, uid, [])[0]
        key_process_value = self.pool.\
                                get('df.internal.control.key.process.value').\
                                        browse(cr, uid, key_process_value_id).value
        reads = self.read(cr, uid, ids, ['result_porcent_impact'], context=context)

        for read in reads:
            percent_impact = read['result_porcent_impact']
            res[read['id']] = True if percent_impact >= key_process_value else False
        return res

    _columns = {
        'subprocess_id':
            fields.many2one('df.internal.control.subprocess', 'Subprocess',
                            required=True),
        'key_process_id':
            fields.many2one('df.internal.control.key.process', 'Key Process',
                            required=True, ondelete='cascade'),
        'key_subprocess_strategic_ids':
            fields.one2many('df.internal.control.key.subprocess.strategic',
                            'key_subprocess_id',
                            'Key Subprocess Strategic'),
        'is_key_subprocess':
            fields.function(_function_get_key_subprocess_value,
                            string='Is Key Subprocess', type='boolean'),
        'result_total':
            fields.function(_function_get_result_total, type='float',
                            string='Total of Points', store=True),
        'result_sum_impact':
            fields.function(_function_get_result_sum_impact, type='float',
                            string='Sum', store=True),
        'result_porcent_impact':
            fields.function(_function_get_result_porcent_impact, type='float',
                            string='Percent (%)', store=True),
        'process_id':
            fields.related('key_process_id', 'process_id', string='Process',
                           type='many2one',
                           relation='df.internal.control.process',
                           readonly=True, store=True)
    }

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                            context=None, toolbar=False, submenu=False):
        res = super(df_internal_control_key_subprocess, self).fields_view_get(cr, uid,
        view_id, view_type, context=context, toolbar=toolbar, submenu=submenu)

        if view_type == 'form' and context.get('process_id', False):
            domain = "[('process_id', '=', " + str(context.get('process_id')) + ")]"
            doc = etree.XML(res['arch'])
            node = doc.xpath("//field[@name='subprocess_id']")[0]
            node.set('domain', str(domain))
            res['arch'] = etree.tostring(doc)
        return res

    def onchange_subprocess_domain(self, cr, uid, ids, key_process_id, context=None):
        values = {}
        if key_process_id:
            key_process_obj = self.pool.\
                                    get('df.internal.control.key.process').\
                                        browse(cr, uid, key_process_id)
            values = {
                'domain': {
                      'subprocess_id': [('process_id', '=', key_process_obj.process_id.id)]
                },
                'value': {
                    'subprocess_id': None
                }
            }
        return values

df_internal_control_key_subprocess()
