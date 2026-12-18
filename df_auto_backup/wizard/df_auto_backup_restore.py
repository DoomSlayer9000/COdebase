from osv import fields, osv
from tools.translate import _
import base64
import logging
from openerp.addons.web.common.http import LocalConnector
from openerp.osv.orm import except_orm
from openerp import tools
import os

_logger = logging.getLogger(__name__)

class df_auto_backup_restore(osv.osv_memory):
    _name = "df.auto.backup.restore"
    _inherit = "ir.wizard.screen"
    _description = "Restore Database Backup"

    _columns = {
        'name': fields.char('Restored Database', size=200, required=True),
        'state':fields.selection([('init', 'init'), ('done', 'done')], 'state', readonly=True),
    }
    _defaults = {
        'state': 'init',
        'name': lambda self, cr, uid, context : context['name'] if context and 'name' in context else None,
    }

    def restore(self, cr, uid, ids , context={}):
        backup = self.pool.get('df.auto.backup.path').browse(cr, uid, context['active_id'])
        if os.path.exists(backup.file_path):
            fp = open(backup.file_path, 'r')
            data = base64.b64encode(fp.read())
            fp.close()
            admin = tools.config['admin_passwd']
            db = self.browse(cr, uid, ids[0]).name
            try:
                LocalConnector().send('db', 'restore', *(admin, db, data))
                backup.write({
                              'restored_db': db
                            })
                self.write(cr, uid, ids, {'name': db, 'state': 'done'}, context=context)
                message = _('Restore database %s successful' % (db))
                _logger.info(message)
                self.log(cr, uid, ids[0], message)
            except Exception, e:
                _logger.exception("Could'nt restore database %s. %s " % (db, e))
                if hasattr(e, 'faultCode') and e.faultCode == 'Database already exists':
                    raise except_orm(_('Restore Database'), _('Database %s already exists') % (db))
                raise except_orm(_('Restore Database'), e)
        else:
            _logger.exception("Could'nt restore database. File %s not exist." % (backup.file_path))
            try:
                backup.unlink()
            except Exception, e:
                _logger.exception("Could'nt unlink %s. %s " % (backup, e))
        return False

df_auto_backup_restore()
