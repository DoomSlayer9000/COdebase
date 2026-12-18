# -*- coding: utf-8 -*-
'''
Created on Nov 27, 2012

@author: underworld
'''
#from osv import fields, osv
from openerp import SUPERUSER_ID


class df_approval_document_sync(object):
    """ Create the foreign keys record for the model in the install/update
        proccess to sync with the already created records that exists prior
        to model installation.
        """
    def _auto_end(self, cr, context=None):
        """ Create the foreign keys records for the given model.
            
            :param cr: database cursor
            :param context: (optional) context arguments, like lang, time zone
            """
        super(df_approval_document_sync, self)._auto_end(cr, context=context)
        if self._inherits and \
                "df.approval.committee.document" in self._inherits.keys():
            model_obj = self.pool.get('df.approval.committee.document')
            model_field = self._inherits["df.approval.committee.document"]
            
            if self.search_count(cr, SUPERUSER_ID,
                                 [(model_field, '=', False)],
                                 context=context):
                for id in self.search(cr, SUPERUSER_ID,
                                      [(model_field, '=', False)],
                                      context=context):
                    document_id = model_obj.create(cr, SUPERUSER_ID, {
                                                       'document_type':
                                                            self._name,
                                                       'pending_state':
                                                            self._defaults.get(
                                                                'pending_state',
                                                                ''),
                                                        'date_field': self._defaults.get(
                                                                'date_field',
                                                                False),
                                                   }, 
                                                   context=context)
                    context['no_store_function'] = True
                    self.write(cr, SUPERUSER_ID, id, 
                               {model_field: document_id},
                               context=context)
                    del context['no_store_function']
                cr.commit()
    
    def unlink(self, cr, uid, ids, context=None):
        """ Delete the foreign keys records for the given model ids
            
            :param cr: database cursor
            :param uid: current user id
            :param ids: id or list of ids
            :param context: (optional) context arguments, like lang, time zone
            :return: True
            :raise AccessError: * if user has no unlink rights on the requested
                                  object
                                * if user tries to bypass access rules for unlink
                                  on the requested object
            :raise UserError: if the record is default property for other records
            """
        if not ids:
            return True
        
        if (self._inherits and
                "df.approval.committee.document" in self._inherits.keys()):
            model_obj = self.pool.get('df.approval.committee.document')
            model_field = self._inherits["df.approval.committee.document"]
            model_ids = [rec[model_field] for rec in self.read(cr, uid, ids,
                                                               [model_field],
                                                               context=context)]
            unlink_ids = []
            if model_ids:
                for t in model_ids:
                    unlink_ids.append(t[0])
                    
            super(df_approval_document_sync, self).unlink(cr, uid, ids, 
                                                          context=context)
            model_obj.unlink(cr, uid, unlink_ids, context=context)
        
        return True
    
    def _store_get_values(self, cr, uid, ids, fields, context):
        """Returns an ordered list of fields.functions to call due to
           an update operation on ``fields`` of records with ``ids``,
           obtained by calling the 'store' functions of these fields,
           as setup by their 'store' attribute.

           :return: [(priority, model_name, [record_ids,], [function_fields,])]
        """
        if (context and isinstance(context, dict) and 
                'no_store_function' in context and 
                context['no_store_function']):
            return []
        return super(df_approval_document_sync, self)._store_get_values(
                                                cr, uid, ids, fields, context)

