# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution    
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>). All Rights Reserved
#    $Id$
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
from tools.translate import _
import socket
import logging
import time
import base64
import netsvc
from openerp.addons.web.common.http import LocalConnector
from openerp.addons.base.ir.ir_cron import str2tuple
from openerp import tools
import os

_logger = logging.getLogger(__name__)

def execute(connector, method, *args):
    res = False
    try:
        res = getattr(connector, method)(*args)
    except socket.error, e:
            raise e
    return res

class df_auto_backup_job(osv.osv):
    _inherit = 'ir.cron'
    _name = 'ir.cron'
    _rec_name = 'name'
    _columns = {
        'backup_ids': fields.one2many('df.auto.backup', 'cron_id', 'Backups'),
                }
    _defaults = {
        'model' : lambda self, cr, uid, context : context['model'] if context and 'model' in context else None,
        'function' : lambda self, cr, uid, context : context['function'] if context and 'function' in context else None,
    }

    def _callback(self, cr, uid, model_name, method_name, args, job_id):
        """ Run the method associated to a given job

        It takes care of logging and exception handling.

        :param model_name: model name on which the job method is located.
        :param method_name: name of the method to call when this job is processed.
        :param args: arguments of the method (without the usual self, cr, uid).
        :param job_id: job id.
        """
        args = str2tuple(args)
        model = self.pool.get(model_name)
        if model and hasattr(model, method_name):
            method = getattr(model, method_name)
            try:
                log_depth = (None if _logger.isEnabledFor(logging.DEBUG) else 1)
                netsvc.log(_logger, logging.DEBUG, 'cronba.object.execute', (cr.dbname, uid, '*', model_name, method_name) + tuple(args), depth=log_depth)
                if _logger.isEnabledFor(logging.DEBUG):
                    start_time = time.time()
                if isinstance(model, df_auto_backup):
                    method(cr, uid, job_id)
                else:
                    method(cr, uid, *args)
                if _logger.isEnabledFor(logging.DEBUG):
                    end_time = time.time()
                    _logger.debug('%.3fs (%s, %s)' % (end_time - start_time, model_name, method_name))
            except Exception, e:
                self._handle_callback_exception(cr, uid, model_name, method_name, args, job_id, e)
df_auto_backup_job()

class df_auto_backup(osv.osv):
    _name = 'df.auto.backup'
    _rec_name = 'db'

    def get_db_list(self, cr, uid, context={}):
        db_list = LocalConnector().send('db', 'list')
        db_list = [(l, l) for l in db_list]
        return db_list

    def get_addons_path(self, cr, uid, context={}):
        addons_path = tools.config['addons_path'].split(',')[-1]
        addons_path = os.path.join(addons_path, 'backups')
        return addons_path

    _columns = {
                'db' : fields.selection(get_db_list, 'Database', required='True', help='Database you want to schedule backups for'),
                'backup_dir' : fields.char('Absolute Path', size=100, help='Absolute path for storing the backups', required='True'),
                'cron_id' : fields.many2one('ir.cron', 'Scheduled', required=True, ondelete="cascade", domain="[('model', '=', 'df.auto.backup')]"),
                'path_ids' : fields.one2many('df.auto.backup.path', 'backup_id', 'Backup Path'),
                }

    _defaults = {
                 'backup_dir' : get_addons_path,
                 }
    _sql_constraints = [
                        ('uq_db', 'UNIQUE (db)', _('You cannot have two backup with the same database!'))
    ]

    def unlink(self, cr, uid, ids, context=None):
        if isinstance(ids, (int, long)):
            ids = [ids]
        bks = self.browse(cr, uid, ids)
        for bk in bks:
            if os.path.isdir(bk.backup_dir) and os.listdir(bk.backup_dir):
                backup_dir = os.path.join(bk.backup_dir, bk.db)
                lstdir = os.listdir(backup_dir)
                for f in lstdir:
                    os.remove(os.path.join(backup_dir, f))
                os.removedirs(backup_dir)
            else:
                if os.path.isdir(bk.backup_dir):
                    os.rmdir(bk.backup_dir)
        super(df_auto_backup, self).unlink(cr, uid, ids, context)

    def schedule_backup(self, cr, uid, job_id):
        job = self.pool.get('ir.cron').browse(cr, uid, job_id)
        for rec in job.backup_ids:
                backup_dir = os.path.join(rec.backup_dir, rec.db)
                try:
                    if not os.path.isdir(backup_dir):
                        os.makedirs(backup_dir)
                except:
                    raise
                bkp_file = '%s_%s.backup' % (rec.db, time.strftime('%Y%m%d_%H_%M_%S'))
                file_path = os.path.join(backup_dir, bkp_file)
                fp = open(file_path, 'wb')

                bkp = ''
                admin = tools.config['admin_passwd']
                try:
                    bkp = LocalConnector().send('db', 'dump', admin, rec.db)
                    _logger.info('Dump db successful: %s in %s' % (rec.db, file_path))
                except:
                    _logger.exception("Could'nt backup database %s. Bad database administrator password " % (rec.db))
                    continue
                bkp = base64.decodestring(bkp)
                fp.write(bkp)
                fp.close()
                self.pool.get('df.auto.backup.path').create(cr, uid,
                {
                    'restored_db': '',
                    'file_path': file_path,
                    'backup_id': rec.id,
                })
df_auto_backup()

class df_auto_backup_path(osv.osv):
    _name = 'df.auto.backup.path'
    _rec_name = 'file_path'
    _columns = {
        'restored_db': fields.char('Restored Database', size=200),
        'file_path': fields.char('Backup Path', size=254),
        'backup_id': fields.many2one('df.auto.backup', 'Backup Config', select=True, ondelete="cascade"),
    }

    def unlink(self, cr, uid, ids, context=None):
        if isinstance(ids, (int, long)):
            ids = [ids]
        bks = self.browse(cr, uid, ids)
        for bk in bks:
            if os.path.exists(bk.file_path):
                os.remove(bk.file_path)
                bkdir = os.path.dirname(bk.file_path)
                try:
                    if not os.listdir(bkdir):
                        os.rmdir(bkdir)
                except:
                    pass
        super(df_auto_backup_path, self).unlink(cr, uid, ids, context)

    def action_db_restore(self, cr, uid, ids, context):
        db = str(os.path.basename(self.browse(cr, uid, ids[0]).file_path).split('.')[0])
        res = {
            'domain': str([]),
            'name': 'Restore Database',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'df.auto.backup.restore',
            'view_id': False,
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {'name':db},
        }
        return res
df_auto_backup_path()
