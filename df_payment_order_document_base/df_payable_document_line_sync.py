from openerp import SUPERUSER_ID
from osv.fields import function

class df_payable_document_line_sync(object):
    
    """ Create the foreign keys record for the model in the install/update
        process to sync with the already created records that exists prior
        to model installation.
        """
    def _auto_end(self, cr, context=None):
        """ Create the foreign keys records for the given model."""
        super(df_payable_document_line_sync, self)._auto_end(cr, context=context)
        if self._inherits and \
                "df.payment.order.payable.document.line" in self._inherits.keys():
            model_obj = self.pool.get('df.payment.order.payable.document.line')
            model_field = self._inherits['df.payment.order.payable.document.line']
            
            if self.search_count(cr, SUPERUSER_ID,
                                 [(model_field, '=', False)],
                                 context=context):
                for id in self.search(cr, SUPERUSER_ID,
                                      [(model_field, '=', False)],
                                      context=context):
                    model = self._defaults.get('model', '')                    
                    model_parent = None
                    model_parent_field = None
                    for field, definition in self.fields_get(cr, SUPERUSER_ID, context=context).iteritems():
                        if definition['type'] != 'many2one':
                            continue
                        if definition['relation']:
                            model_parent = self.pool.get(definition['relation'])
                            if model_parent._inherits and 'df.payment.order.payable.document' in model_parent._inherits.keys():
                                model_parent_field = model_parent._inherits['df.payment.order.payable.document']
                                break
                            
                    if model_parent_field:
                        data = self.read(cr, SUPERUSER_ID, id, [field], context=context)
                        if data:
                            parent_id = model_parent.read(cr, SUPERUSER_ID, data[field][0],
                                                          [model_parent_field], context=context)[model_parent_field][0]
                            if parent_id:
                                document_line_id = model_obj.create(cr, SUPERUSER_ID, {
                                                               'model': model,
                                                               'payable_document_id': parent_id,
                                                               }, context=context)
                                context['no_store_function'] = True
                                context['sync'] = True
                                self.write(cr, SUPERUSER_ID,
                                           id, { model_field: document_line_id, 'payable_document_id': parent_id},
                                           context=context)
                                del (context['no_store_function'])
                                del (context['sync'])
                cr.commit()
    
    def unlink(self, cr, uid, ids, context=None):
        """ Delete the foreign keys records for the given model ids"""
        if not ids:
            return True
        
        if self._inherits and \
                "df.payment.order.payable.document.line" in self._inherits.keys():
            model_obj = self.pool.get('df.payment.order.payable.document.line')
            model_field = self._inherits['df.payment.order.payable.document.line']
            model_ids = [rec[model_field][0] for rec in self.read(cr, uid, ids,
                                                               [model_field],
                                                               context=context)]
            unlink_ids = []
            if model_ids:
                for m in model_ids:
                    unlink_ids.append(m)
                
            super(df_payable_document_line_sync, self).unlink(cr, uid, ids,
                                                          context=context)
            model_obj.unlink(cr, uid, unlink_ids, context=context)
        
        return True

    def _store_get_values(self, cr, uid, ids, fields, context):
        if ((hasattr(self, '_name') and 'df.payment.order.payable.document' in self._name
                and context and isinstance(context, dict) 
                and 'no_store_function' in context 
                and context['no_store_function']) or ('sync' in context 
                and context['sync'])):
            
            return []
        
        return super(df_payable_document_line_sync, self)._store_get_values(
                                                cr, uid, ids, fields, context)
