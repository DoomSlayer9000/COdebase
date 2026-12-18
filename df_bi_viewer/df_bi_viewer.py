from osv import osv
from osv import fields,osv
import netsvc
from tools.translate import _

WIDGET_STATE = [('recent', 'Recent'),('saved','Saved'), ('to_open','To open')]

class df_bi_widget(osv.osv):
    _name = "df.bi.widget"    
    _description = "Widget"    
    _columns = {                
        'name': fields.char('Name', size=60, required=True),
        'category': fields.many2one("df.bi.widget.category","Category", required=True),
        'description': fields.text(_('Description'), size=200, required=False),
        'type': fields.selection([('table', 'Table'),('bar', 'Bar'),('line', 'Line'),('pie', 'Pie')],"Widget'type"),
        'state' : fields.selection(WIDGET_STATE,'Widget state'),
        'schema_id': fields.many2one('df.bi.schema','Schema',ondelete = 'cascade'),
        'cube_id': fields.many2one('df.bi.cube','Cube',ondelete = 'cascade'),
        'rows': fields.many2many('df.bi.level',
                 'df_bi_widget_rows',
                 'widget_id',
                 'level_id',
                 'Rows',ondelete = 'cascade'),#fields.char('Rows',size = 200),
        'columns': fields.many2many('df.bi.level',
                 'df_bi_widget_columns',
                 'widget_id',
                 'level_id',
                 'Columns',ondelete = 'cascade'),#fields.char('Columns',size = 200),
        'measures': fields.many2many('df.bi.measure',
                 'df_bi_widget_measures',
                 'widget_id',
                 'measure_id',
                 'Measures',ondelete = 'cascade'),#fields.char('Measures',size = 200),
        'filters': fields.many2many('df.bi.level.filter',
                 'df_bi_widget_filters',
                 'widget_id',
                 'filter_id',
                 'Filters')
    }  
    
    def get_filtes(self,cr, uid):
        filters = '''<div id="dashboard-filter-container">
                    <span>Fecha:</span>
                    <select>
                        <option>fecha %s</option>
                        <option>fecha2</option>
                    </select>
                    <a href="#">x</a>
                </div>''' %('ex')
        return filters 
    
    def get_widgets_data(self,cr, uid, ordered = None):
        category = self.pool.get('df.bi.widget.category')
        category_ids = category.search(cr,uid,[])
        categories = category.browse(cr,uid, category_ids)
        if ordered:
            categories.sort(key=lambda x: x['name'])

        result = {}
        for category in categories:
            widget_ids = self.search(cr, uid, [('category','=', category.id)])
            widgets = self.browse(cr,uid, widget_ids)
            widgets_list = []
            for widget in widgets:
                widgets_list.append([widget.id, widget.name, widget.type, widget.description])
            result[category.name] = widgets_list
        return result


    def save (self,cr,uid,attr):
        
        rows_ids = [int(r['numerical_id'].split('_')[-1]) for r in attr['rows']]
        columns_ids = [int(c['numerical_id'].split('_')[-1]) for c in attr['columns']]
        measures_ids = [int(m['numerical_id'].split('_')[-1]) for m in attr['measures']]
        filters_ids = [int(f) for f in attr['filters']]
        self.write(cr,uid,int(attr['id']),{'type':attr['type'],
                               'state':'saved',
                               'schema_id':int(attr['schema']),
                               'cube_id': int(attr['cube']),
                               'rows':[(6,0,rows_ids)],
                               'columns':[(6,0,columns_ids)],
                               'measures':[(6,0,measures_ids)],
                               'filters':[(6,0,filters_ids)]})
    def get_by_id(self,cr,uid,id):
        
        widget = self.browse(cr,uid,id)
        cube = self.pool.get('df.bi.cube').browse(cr,uid,widget.cube_id.id)
        cube_name = cube.name
        schema = self.pool.get('df.bi.schema').browse(cr,uid,widget.schema_id.id)
        schema_name = schema.name
        rows = []
        columns = []
        measures = []
        for r in widget.rows:
            row = {}
            row['name'] = r.name
            row['label'] = r.label
            id,num_id,f_id = self.get_data(r, 'level', widget.cube_id, widget.schema_id,widget.filters)
            row['id'] = id
            row['numerical_id'] = num_id
            row['filter_id'] = f_id
            rows.append(row)
        for c in widget.columns:
            column = {}
            column['name'] = c.name
            column['label'] = c.label
            id,num_id,f_id = self.get_data(c, 'level', widget.cube_id, widget.schema_id,widget.filters)
            column['id'] = id
            column['numerical_id'] = num_id
            column['filter_id'] = f_id
            columns.append(column)
        for m in widget.measures:
            measure = {}
            measure['name'] = m.name
            measure['label'] = m.name
            id,num_id,f_id = self.get_data(m, 'measures', widget.cube_id, widget.schema_id,[])
            measure['id'] = id
            measure['numerical_id'] = num_id
            measures.append(measure)
            
        return {'name':widget.name,'type':widget.type,'cube':{'id':widget.cube_id.id,'name':cube_name},
                'schema':{'id':widget.schema_id.id,'name':schema_name},'rows':rows,
                'columns':columns,'measures':measures}
        
    def get_data(self,level,type,cube_id,schema_id,filters):
        
        id = ''
        num_id = ''
        filter_id = ''
        
        if(type == 'level'):
            
            id += level.hierarchy_id.dimension_id.name+'_'+level.hierarchy_id.name+'_'+level.name
            for du in level.hierarchy_id.dimension_id.dimension_usages_ids:
                if(du.cube_id == cube_id and du.cube_id.schema_id == schema_id):
                    num_id += str(schema_id.id)+'_'+str(cube_id.id)+'_'+str(du.id)+'_'+str(level.hierarchy_id.id)+'_'+str(level.id)
                    break
            for f in filters:
                if(f.level.id == level.id):
                    filter_id = str(f.id)
                    break;
            
        else:
            id += level.name
            num_id += str(schema_id.id)+'_'+str(cube_id.id)+'_'+str(level.id)
        return id,num_id,filter_id   
    
    def edit_update(self, cr, uid, ids, context=None):
        
        self.write(cr, uid, ids[0], {'state': 'to_open'})
        if context == True:
            return {'type': 'ir.actions.act_window_close'}
        else:
            return {
                    
                'type': 'ir.actions.client',
                'tag': 'df.bi.viewer.ui',
                'res_model' : 'df.bi.widget',
                'name' : 'Edit Widget'
            }
    def open_saved(self, cr, uid):
        """
        Get id from widget that has (state = 'to_open').
        and return its id or False.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        
        """
        opened_widgets_ids = self.search(cr,uid,[('state','=','to_open')])
        if len(opened_widgets_ids) > 0:
            self.write(cr, uid, opened_widgets_ids, {'state': 'saved'})
            return opened_widgets_ids[0]
        return False
    
    def delete_widget(self,cr,uid, id):
        self.unlink(cr, uid, id)
        
    def has_widgets_to_open(self,cr,uid):
        if(len(self.search(cr,uid,[])) > 0 ):
            return True
        return False
            
        
    
df_bi_widget()

class df_bi_widget_category(osv.osv):
    _name = "df.bi.widget.category"    
    _description = "Widget categories"    
    _columns = {                
        'name': fields.char('Name', size=24, required=True),
     }
    _sql_constraints = [('name_unique','unique (name)', 'This name already exist.'),]
df_bi_widget_category()