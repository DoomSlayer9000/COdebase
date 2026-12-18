openerp.df_security_extensions_admin = function(openerp) {
	 
	var QWeb = openerp.web.qweb,
    _t = openerp.web._t;
    openerp.web.Database.include({
    	init: function(parent, element_id, option_id) {
    		this._super(parent, element_id, option_id);
    	     $.validator.addMethod('matches_password_rule', function (s , _, re) {
	          
    			     return m_password(s);
					}, _t("Weak password "));// | Contrase&ntilde;a Debil
    	}
    });
};
function  m_password(str ){
	tmp= str.replace( /^\s*/, "" );
	 e_str= tmp.replace( /\s*$/, "" );
	 if(e_str.length < 6) return false ;
	 
	 digits= new RegExp(/[0-9]+/); 
	 smallL= new RegExp(/[a-z]+/); 
	 upperL= new RegExp(/[A-Z]+/); 
	 simbols= new RegExp( "[\\.,!,@,#,$,%,^,&,*,\\(,\\),_,~,-,:,;,<,>,=,\\[,?,/,\\\\,=,\\+,{,},|,\\],\\|,\\,]+" ); 
	 
   if(! digits.test(e_str)) return false ;
   if(! smallL.test(e_str)) return false ;
   if(! upperL.test(e_str)) return false ;
   if(! simbols.test(e_str)) return false ;
   
   
   return true ;
   
	          
	        }
