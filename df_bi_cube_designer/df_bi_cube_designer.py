from osv import osv
from osv import fields,osv

class df_bi_user_data(osv.osv):
    _name = 'df.bi.user.data'
    _description = 'User data'
    _rec_name = 'rec_name'
    
    def _get_compound_name(self,cr,uid,ids,field_name,arg,context = {}):
        res = {}
        req_ids = self.browse(cr,uid,ids)
        for c in req_ids:
            res[c.id] = '[%s-%s]'%(c.last_designer_node, c.user)
        return res
    
    def get_logued_user(self,cr,uid,context={}):
        return uid
     
    def read_data(self, cr, uid):
        user_data_ids = self.search(cr,uid,[('user.id','=',uid)])
        res = self.read(cr, uid, user_data_ids)
        if res:
            return res[0]['last_designer_node']
        else:
            return ""
    
    def create_data(self, cr, uid,data):
        user_data_ids = self.search(cr,uid,[('user.id','=',uid)])
        if user_data_ids:
            self.write(cr,uid,user_data_ids,data)
        else:
            self.create(cr,uid,data)
    
    _columns = {
                'rec_name': fields.function(_get_compound_name,method = True,type = 'char',string = 'Identifier',size = 40 ),   
                'last_designer_node': fields.char('Designer Node', required=True, size=128),
                'user':fields.many2one('res.users', 'User', required=True)
                }
    _defaults = {
                 'user': get_logued_user
                 }  
    _sql_constraints = [
         ('user_uniq', 'unique(user)', 'The user must be unique!'),                    
        ]    
df_bi_user_data()
