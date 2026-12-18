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


class df_issue_problem_procurement_wizard(osv.osv_memory):
    _name = "df.issue.problem.procurement.wizard"
    _description = "Issue Problem Procurement Wizard"
        
    _columns = {  
        'product_dummy_ids': fields.dummy(string='Product', 
                                            type='char'),        
        'product_ids': fields.many2many('df.issue.asset', 
                                       'df_issue_asset_relation',
                                       'df_issue_problem_procurement_wizard_id', 'product_id','Products'),
        'location_id': fields.many2one('stock.location', 'Destiny Location', required = True)       
    }
    
    def default_get(self, cr, uid, fields, context=None):
        context = context or {} 
        res = super(df_issue_problem_procurement_wizard, self).default_get(cr, 
                                          uid, fields, context=context)
        problem_id = context and context.get('problem_id', False)
         
        issue_asset_pool = self.pool.get('df.issue.asset')   
        issue_asset_ids = issue_asset_pool.search(cr, uid, 
                                        [('problem_id', '=', problem_id),
                                         ('type', '=', 'product'),
                                         ('state', '=', 'new'),])
        res['product_dummy_ids'] = str(issue_asset_ids)       
        if context.has_key('product_id'):
            res['product_ids'] = [context['product_id']]
        else:          
            res['product_ids'] = issue_asset_ids
        return res
    
    def make_procure(self, cr, uid, ids, context=None):         
        issue_asset_pool = self.pool.get('df.issue.asset')        
        for product_wizard in self.browse(cr, uid, ids, context=context):            
            for product in product_wizard.product_ids:
                issue_asset_pool.generate_procurement(cr, uid, product, product_wizard.location_id.id)  
        return {'type': 'ir.actions.act_window_close'} 
      
df_issue_problem_procurement_wizard()



