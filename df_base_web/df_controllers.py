# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (http://tiny.be). All Rights Reserved
#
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
#    along with this program.  If not, see http://www.gnu.org/licenses/.
#
##############################################################################
from web.controllers.main import Reports, Export, Database
from web.controllers.main import ExcelExport
from web.controllers.main import Binary
from web.controllers.main import View
from web.controllers.main import Action
from web import common
import openerp.pooler as pooler
from openerp.pooler import get_db_and_pool
import web.common.http as openerpweb
import base64
import operator
import simplejson
import time
import zlib
import logging
import datetime

_logger = logging.getLogger(__name__)

class Binary(Binary):
    _cp_path = "/web/binary"

    @openerpweb.httprequest
    def saveas_ajax(self, req, data, token):
        jdata = simplejson.loads(data)
        model = jdata['model']
        field = jdata['field']
        id = jdata.get('id', None)
        filename_field = jdata.get('filename_field', None)
        context = jdata.get('context', dict())

        context = req.session.eval_context(context)
        Model = req.session.model(model)
        fields = [field]
        if filename_field:
            fields.append(filename_field)
        if id:
            res = Model.read([int(id)], fields, context)[0]
        else:
            res = Model.default_get(fields, context)

        if res.has_key('file') and not res['file']:
            res.pop('file')
        if res.has_key('filename') and not res['filename']:
            res.pop('filename')

        filecontent = base64.b64decode(res.get(field, ''))
        if not filecontent:
            exit
            #raise ValueError("No content found for field '%s' on '%s:%s'" % (field, model, id))
        else:
            filename = '%s_%s' % (model.replace('.', '_'), id)
            if filename_field:
                filename = res.get(filename_field, '') or filename
            return req.make_response(filecontent,
                headers=[('Content-Type', 'application/octet-stream'),
                        ('Content-Disposition', 'attachment; filename="%s"' % filename)],
                cookies={'fileToken': token})

    @openerpweb.httprequest
    def upload(self, req, callback, ufile):
        # TODO: might be useful to have a configuration flag for max-length file uploads
        try:
            out = """<script language="javascript" type="text/javascript">
                        var method = %s;
                        var arg = %s;
                        var win = window.top.window,
                            callback = win[method];
                        console.log(typeof(callback));
                        if (typeof(callback) === 'function') {
                            callback.apply(this, arg);
                        }
                        else {
                            if (typeof(callback) === 'object') {
                                win[method] = win['id_iframe_up'];
                                win['id_iframe_up'].apply(this, arg);
                            }
                            else {
                                win.jQuery('#oe_notification', win.document).notify('create', {
                                    title: "Ajax File Upload",
                                    text: "Could not find callback"
                                });
                            }
                        }
                    </script>"""
            data = ufile.read()
            args = [len(data), ufile.filename,
                    ufile.content_type, base64.b64encode(data)]
        except Exception, e:
            args = [False, e.message]
        return out % (simplejson.dumps(callback), simplejson.dumps(args))

    @openerpweb.httprequest
    def upload_attachment(self, req, callback, model, id, ufile):
        context = req.session.eval_context(req.context)
        Model = req.session.model('ir.attachment')
        try:
            out = """<script language="javascript" type="text/javascript">
                        var method = %s;
                        var arg = %s;
                        var win = window.top.window,
                            callback = win[method];
                        if (typeof(callback) === 'function') {
                            callback.call(this, arg);
                        }
                        else {
                            win[method] = win['id_iframe'];
                            win['id_iframe'].apply(this, arg);
                        }
                    </script>"""
            attachment_id = Model.create({
                'name': ufile.filename,
                'datas': base64.encodestring(ufile.read()),
                'datas_fname': ufile.filename,
                'res_model': model,
                'res_id': int(id)
            }, context)
            args = {
                'filename': ufile.filename,
                'id':  attachment_id
            }
        except Exception, e:
            args = { 'error': e.message }
        return out % (simplejson.dumps(callback), simplejson.dumps(args))

class Export(Export):
    _cp_path = "/web/export"

    @openerpweb.httprequest
    def index(self, req, data, token):
        model, fields, ids, domain, import_compat = \
            operator.itemgetter('model', 'fields', 'ids', 'domain',
                                'import_compat')(
                simplejson.loads(data))

        context = req.session.eval_context(req.context)
        Model = req.session.model(model)
        ids = ids or Model.search(domain, 0, False, False, context)

        field_names = map(operator.itemgetter('name'), fields)
        import_data = Model.export_data(ids, field_names, context).get('datas',[])

        if import_compat:
            columns_headers = field_names
        else:
            columns_headers = [val['label'].strip() for val in fields]


        return req.make_response(self.from_data(columns_headers, import_data),
            headers=[('Content-Disposition', 'attachment; filename="%s"' % self.filename(model)),
                     ('Content-Type', self.content_type)],
            cookies={'fileToken': token})

class Reports(Reports):
    _cp_path = "/web/report"

    @openerpweb.httprequest
    def index(self, req, action, token):
        action = simplejson.loads(action)

        report_srv = req.session.proxy("report")
        context = req.session.eval_context(
            common.nonliterals.CompoundContext(
                req.context or {}, action[ "context"]))

        report_data = {}
        report_ids = context["active_ids"]
        if 'report_type' in action:
            report_data['report_type'] = action['report_type']
        if 'datas' in action:
            if 'ids' in action['datas']:
                report_ids = action['datas'].pop('ids')
            report_data.update(action['datas'])

        report_id = report_srv.report(
            req.session._db, req.session._uid, req.session._password,
            action["report_name"], report_ids,
            report_data, context)

        report_struct = None
        while True:
            report_struct = report_srv.report_get(
                req.session._db, req.session._uid, req.session._password, report_id)
            if report_struct["state"]:
                break

            time.sleep(self.POLLING_DELAY)

        db, pool = get_db_and_pool(req.session._db)
        cr = db.cursor()
        uid = req.session._uid
        lng = context.get('lang', False) or 'en_US'
        trans = pool.get('ir.translation')
        action['report_name'] = trans._get_source(cr, uid, 'ir.actions.report.xml',
                                                  'model', lng,
                                                  action['report_name']) or action['report_name']
        report = base64.b64decode(report_struct['result'])
        if report_struct.get('code') == 'zlib':
            report = zlib.decompress(report)
        report_mimetype = self.TYPES_MAPPING.get(
            report_struct['format'], 'octet-stream')
        return req.make_response(report,
             headers=[
                 ('Content-Disposition', 'attachment; filename="%s.%s"' % (action['report_name'], report_struct['format'])),
                 ('Content-Type', report_mimetype),
                 ('Content-Length', len(report))],
             cookies={'fileToken': token})

class Database(Database):
    _cp_path = "/web/database"

    @openerpweb.httprequest
    def backup(self, req, backup_db, backup_pwd, token):
        db_dump = base64.b64decode(
            req.session.proxy("db").dump(backup_pwd, backup_db))
        filename = "%(db)s_%(timestamp)s.dump" % {
            'db': backup_db,
            'timestamp': datetime.datetime.utcnow().strftime(
                "%Y-%m-%d_%H-%M-%SZ")
        }
        return req.make_response(db_dump,
            [('Content-Type', 'application/octet-stream; charset=binary'),
             ('Content-Disposition', 'attachment; filename="' + filename + '"')],
            {'fileToken': token}
        )
