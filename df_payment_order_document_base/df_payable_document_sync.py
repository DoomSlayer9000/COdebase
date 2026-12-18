from openerp import SUPERUSER_ID

class df_payable_document_sync(object):
    """ Create the foreign keys record for the model in the install/update
        proccess to sync with the already created records that exists prior
        to model installation.
        """
    def _auto_end(self, cr, context=None):
        """ Create the foreign keys records for the given model."""
        super(df_payable_document_sync, self)._auto_end(cr, context=context)
        if self._inherits and \
                "df.payment.order.payable.document" in self._inherits.keys():
            model_obj = self.pool.get('df.payment.order.payable.document')
            model_field = self._inherits['df.payment.order.payable.document']
            
            if self.search_count(cr, SUPERUSER_ID,
                                 [(model_field, '=', False)],
                                 context=context):
                for id in self.search(cr, SUPERUSER_ID,
                                      [(model_field, '=', False)],
                                      context=context):
                    model = self._defaults.get('model', '')
                    document_id = model_obj.create(cr, SUPERUSER_ID, {'model': model}, context=context)
                    self.write(cr, SUPERUSER_ID, id,
                               {model_field: document_id},
                               context=context)
                cr.commit()
    
    def unlink(self, cr, uid, ids, context=None):
        """ Delete the foreign keys records for the given model ids"""
        if not ids:
            return True
        
        if self._inherits and \
                "df.payment.order.payable.document" in self._inherits.keys():
            model_obj = self.pool.get('df.payment.order.payable.document')
            model_field = self._inherits["df.payment.order.payable.document"]
            model_ids = [rec[model_field][0] for rec in self.read(cr, uid, ids,
                                                               [model_field],
                                                               context=context)]
            unlink_ids = []
            if model_ids:
                for m in model_ids:
                    unlink_ids.append(m)
                
            super(df_payable_document_sync, self).unlink(cr, uid, ids,
                                                          context=context)
            model_obj.unlink(cr, uid, unlink_ids, context=context)
        
        return True
    
    def _store_get_values(self, cr, uid, ids, fields, context):
        if (hasattr(self, '_name') and 'df.payment.order.payable.document' in self._name
                and context and isinstance(context, dict) 
                and 'no_store_function' in context 
                and context['no_store_function']):
            return []
        return super(df_payable_document_sync, self)._store_get_values(
                                                cr, uid, ids, fields, context)

