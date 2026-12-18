from osv import fields, osv


class df_account_report_responsibility_act(osv.osv_memory):
    _name = "df_account.report.responsibility.act"
    _description = "Responsibility Act"

    _columns = {
        'receiver_name': fields.many2one('hr.employee', 'Receptor name'),
        'reception_area': fields.many2one('df.resp.area', 'receiving Area'),
    }


    def onchange_reception_area(self, cr, uid, ids, reception_area, context=None):
        res = {'value': {}, 'domain': {}}
        if reception_area:
            reception_area_obj = self.pool.get('df.resp.area')
            rec = reception_area_obj.read(cr, uid, [reception_area])
            a = []

            if rec:
                a.append(rec[0]['responsible'][0])
                for responsible_id in rec[0]['employee_ids']:
                    a.append(responsible_id)
                    # a = rec[0]['responsible_ids']
                res['value']['receiver_name'] = False
                if a:
                    res['domain']['receiver_name'] = ('id', 'in', a),
                else:
                    res['domain']['receiver_name'] = ('id', 'in', (False)),
        return res

    def print_report(self, cr, uid, ids, data, context=None):
        data = {}
        data['form'] = {}
        data['form'].update(self.read(cr, uid, ids, ['receiver_name', 'reception_area'])[0])
        return {
        'type': 'ir.actions.report.xml',
        'report_name': 'df_resp_by_area_report',
        'datas': data
        }

df_account_report_responsibility_act()
