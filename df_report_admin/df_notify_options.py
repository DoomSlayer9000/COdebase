# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
from tools.translate import _
import re
import sys

class df_notify_options(osv.osv):
    _name = "df.notify.options"
    _description = "Squeduled Reports Sending to Users"
    _columns = {
                'frequence': fields.selection([('minutes', 'Minutes'), ('hours', 'Hours'), ('work_days', 'Work Days'), ('days', 'Days'), ('weeks', 'Weeks'), ('months', 'Months')], 'Frequence', help="", required=True),
                'external_user_ids': fields.many2many('df.users.notify', 'df_notify_user_rel', 'notify_id', 'user_id', 'External receivers'),
                'internal_user_ids': fields.many2many('res.users', 'df_notify_system_user_rel', 'notify_id', 'user_id', 'Internal receivers'),
                'report_ids': fields.many2many('ir.actions.report.xml', 'df_notify_report_rel', 'notify_id', 'report_id', 'Reports to send'),
                'init_date': fields.date('Init date', required=True),
                'notify_name': fields.char('Name', size=250, required=True, translate=True),
                'interval_frequence': fields.integer('Interval', required=True),
                'loop_job_id': fields.many2one('ir.cron', 'Continuous job', ondelete='cascade'),
                'to_use': fields.boolean('In use')
                }

    _sql_constraints = [('notify_name_uniq', 'unique(notify_name)', _("The name of the schedule must be unique!"))]

    _defaults = {
        'to_use' : True,
        'init_date' : fields.date.context_today,
        'interval_frequence' : 1,
    }

    def _validate_fields(self, cr, uid, values, context):

        if values.has_key('notify_name'):
            regex = re.match("^([\w])+([\s]|[\w])*$", values['notify_name'])
            if not regex:
                raise osv.except_osv(_('Error'), _("The name just accept letters and numbers!"))

        if values.has_key('interval_frequence'):
            regex = re.match("^[\d]+$", str(values['interval_frequence']))
            if (not regex) or (values['interval_frequence'] == 0):
                raise osv.except_osv(_('Error'), _("Interval must be a positive number other than 0!"))

        if values.has_key('report_ids'):
            if len(values['report_ids'][0][2]) == 0:
                raise osv.except_osv(_('Error'), _("You must specify at least one report for this schedule!"))

        if values.has_key('internal_user_ids') or values.has_key('external_user_ids'):
            if ((len(values.get('internal_user_ids', [[False, False, []]])[0][2]) == 0) and (len(values.get('external_user_ids', [[False, False, []]])[0][2]) == 0)):
                raise osv.except_osv(_('Error'), _("You must specify at least one user for this schedule!"))

        if values.has_key('internal_user_ids'):
            user_list = self.pool.get('res.users').browse(cr, uid, values['internal_user_ids'][0][2], context=context)
            flag = []
            if user_list != []:
                for item in user_list:
                    if item.user_email:
                        flag.append(True)
                    else:
                        flag.append(False)
            if (False in flag):
                raise osv.except_osv(_('Error'), _("Some system users don´t have email address!"))

        return True

    def create(self, cr, uid, values, context=None):
        self._validate_fields(cr, uid, values, context)
        cron_manager = self.pool.get('ir.cron')
        result = super(df_notify_options, self).create(cr, uid, values, context=None)
        cronval = {'name': values['notify_name'],
                   'active': values['to_use'],
                   'interval_number': values['interval_frequence'],
                   'interval_type': values['frequence'],
                   'numbercall':-1,
                   'doall': 0,
                   'model': 'df.report.admin',
                   'function': 'send_to_user',
                   'args': '(%d,)' % result}

        id_created = cron_manager.create(cr, uid, cronval, context=None)
        values['loop_job_id'] = int(id_created)
        super(df_notify_options, self).write(cr, uid, [result], values, context=None)

        return result


    def write(self, cr, uid, ids, values, context=None):
        self._validate_fields(cr, uid, values, context)

        cron_manager = self.pool.get('ir.cron')
        to_update = self.browse(cr, uid, ids[0])
        super(df_notify_options, self).write(cr, uid, ids, values, context=None)

        cronval = {}
        if 'notify_name' in values:
            cronval['name'] = values['notify_name']
        if 'interval_frequence' in values:
            cronval['interval_number'] = values['interval_frequence']
        if 'frequence' in values:
            cronval['interval_type'] = values['frequence']
        if 'to_use' in values:
            cronval['active'] = values['to_use']

        cron_manager.write(cr, uid, [to_update.loop_job_id.id], cronval, context=None)
        return True

    def unlink(self, cr, uid, ids, context=None):
        cron_manager = self.pool.get('ir.cron')
        to_delete = self.browse(cr, uid, ids[0], context=context)
        cron_manager.unlink(cr, uid, [to_delete.loop_job_id.id], context=context)
        result = super(df_notify_options, self).unlink(cr, uid, ids, context=context)
        cr.execute("delete from df_notify_report_rel where notify_id = %d" % (ids[0],))
        return result

df_notify_options()
