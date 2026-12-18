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

from osv import osv, fields


class df_document_view_versions(osv.osv_memory):
    _name = 'df.document.view.versions'
    _description = 'Versions Documents'
    _columns = {
            'ir_attachment_ids':
                    fields.related('ir_attachment_ids', 'ir_attachment_ids',
                                   type='one2many', relation="ir.attachment",
                                   string='Version'),
            'domain_condition': fields.dummy(string='Condition', type='char'),
    }

    def view_versions_documents1(self, cr, uid, ids, context=None):
        print context

    def default_get(self, cr, uid, fields, context=None):
        res = {}
        docs = self.pool.get('ir.attachment')
        res['domain_condition'] = '[]'
        domains = docs.browse(cr, uid, [context['active_id']])[0]
        parent_doc_id = domains.parent_doc_id.id

        def get_all_childs(ids):
            return docs.search(cr, uid, [('parent_doc_id', '=', ids)])

        def get_first_parent(ids, l):
            if docs.browse(cr, uid, ids).parent_doc_id.id == False:
                l.append(ids)
            else:
                get_first_parent(docs.browse(cr, uid, ids).parent_doc_id.id, l)

        def get_all_docs_from(_id, _list):
            list_childs = get_all_childs(_id)
            element = docs.browse(cr, uid, _id)
            if len(list_childs) > 0:
                for child in list_childs:
                    get_all_docs_from(child, _list)
                if element.parent_doc_id:
                    _list.append(str(element.id))
                else:
                    _list.append(str(element.id))
            else:
                _list.append(str(element.id))
            return _list

        if parent_doc_id:
            _list = []
            l = []
            get_first_parent(context['active_id'], l)
            doc_ids = get_all_docs_from(l[0], _list)
            del doc_ids[doc_ids.index(str(context['active_id']), )]
        else:
            _list = []
            doc_ids = get_all_docs_from(domains.id, _list)
            del doc_ids[doc_ids.index(str(domains.id), )]
        res['domain_condition'] = str(doc_ids)
        print res
        return res

df_document_view_versions()
