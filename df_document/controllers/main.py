# -*- coding: utf-8 -*-
import base64
import urllib2
import simplejson
from osv import osv
try:
    import openerp.addons.web.common.http as openerpweb
except ImportError:
    import web.common.http as openerpweb



class Binary(openerpweb.Controller):
    _cp_path = "/df_document/binary"
    
    def content_disposition(self, filename, req):
        filename = filename.encode('utf8')
        escaped = urllib2.quote(filename)
        browser = req.httprequest.user_agent.browser
        version = int((req.httprequest.user_agent.version or '0').split('.')[0])
        if browser == 'msie' and version < 9:
            return "attachment; filename=%s" % escaped
        elif browser == 'safari':
            return "attachment; filename=%s" % filename
        else:
            return "attachment; filename*=UTF-8''%s" % escaped
    
    @openerpweb.jsonrequest
    def upload_attachment(self, req, res_model, res_id, element_ids):
        context = req.session.eval_context(req.context)
        Model = req.session.model('df.document.attachment')
        for element in element_ids:
            attachment_id = Model.create({
                'res_model': res_model,
                'res_id': int(res_id),
                'ir_attachment_id': element
            }, context)

        return {'result': True}
    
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
        filecontent = base64.b64decode(res.get(field, ''))
        if not filecontent:
            raise osv.except_osv("Error", "No content found for field '%s' on '%s:%s'" %
                (field, model, id))
        else:
            filename = '%s_%s' % (model.replace('.', '_'), id)
            if filename_field:
                filename = res.get(filename_field, '') or filename
            return req.make_response(filecontent,
                headers=[('Content-Type', 'application/octet-stream'),
                        ('Content-Disposition', self.content_disposition(filename, req))],
                cookies={'fileToken': int(token)})
    
    @openerpweb.httprequest
    def saveas(self, req, model, field, id=None, filename_field=None, **kw):
        """ Download link for files stored as binary fields.

        If the ``id`` parameter is omitted, fetches the default value for the
        binary field (via ``default_get``), otherwise fetches the field for
        that precise record.

        :param req: OpenERP request
        :type req: :class:`web.common.http.HttpRequest`
        :param str model: name of the model to fetch the binary from
        :param str field: binary field
        :param str id: id of the record from which to fetch the binary
        :param str filename_field: field holding the file's name, if any
        :returns: :class:`werkzeug.wrappers.Response`
        """
        Model = req.session.model(model)
        Model_Att = req.session.model('df.document.attachment')
        context = req.session.eval_context(req.context)
        res = Model_Att.read([int(id)], ['ir_attachment_id'], context=context)[0]
        att_id = res.get('ir_attachment_id', '')[0]
        fields = [field]
        if filename_field:
            fields.append(filename_field)
        if att_id:
            res = Model.read([int(att_id)], fields, context)[0]
        else:
            res = Model.default_get(fields, context)
        filecontent = base64.b64decode(res.get(field, ''))
        if not filecontent:
            return req.not_found()
        else:
            filename = '%s_%s' % ('ir_attachment', att_id)
            if filename_field:
                filename = res.get(filename_field, '') or filename
            return req.make_response(filecontent,
                [('Content-Type', 'application/octet-stream'),
                 ('Content-Disposition', self.content_disposition(filename, req))])

#    def saveas(self, req, model, id=None, **kw):
#        """ Download link for files stored as binary fields.
#
#        If the ``id`` parameter is omitted, fetches the default value for the
#        binary field (via ``default_get``), otherwise fetches the field for
#        that precise record.
#
#        :param req: OpenERP request
#        :type req: :class:`web.common.http.HttpRequest`
#        :param str model: name of the model to fetch the binary from
#        :param str field: binary field
#        :param str id: id of the record from which to fetch the binary
#        :param str filename_field: field holding the file's name, if any
#        :returns: :class:`werkzeug.wrappers.Response`
#        """
#        Model = req.session.model(model)
#        Att = req.session.model('ir.attachment')
#        
#        context = req.session.eval_context(req.context)
#        att_id = Model.search([('id', '=', id)], context=context)
#        
#        res = Model.read([int(id)], ['ir_attachment_id'], context=context)[0]
#        id_ir_att = res.get('ir_attachment_id', '')[0]
#        datas = Att.read([int(id_ir_att)], ['datas'], context=context)
#        #filecontent = base64.b64decode(datas)
#        return req.make_response('filecontent',
#                [('Content-Type', 'application/octet-stream'),
#                 ('Content-Disposition', 'self.content_disposition(filename, req)')])
#        context = req.session.eval_context(req.context)
#        fields = [field]
#        if filename_field:
#            fields.append(filename_field)
#        if id:
#            res = Att.read([int(id)], fields, context)[0]
#        else:
#            res = Att.default_get(fields, context)
#        filecontent = base64.b64decode(res.get(field, ''))
#        if not filecontent:
#            return req.not_found()
#        else:
#            filename = '%s_%s' % (model.replace('.', '_'), id)
#            if filename_field:
#                filename = res.get(filename_field, '') or filename
#            return req.make_response(filecontent,
#                [('Content-Type', 'application/octet-stream'),
#                 ('Content-Disposition', self.content_disposition(filename, req))])
