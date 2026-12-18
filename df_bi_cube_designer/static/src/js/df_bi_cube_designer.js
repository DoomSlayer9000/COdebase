
openerp.df_bi_cube_designer = function (openerp) {
    var _t = openerp.web._t,
        _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;
  
    openerp.web.client_actions.add('df.bi.cube.designer.ui', 'openerp.df_bi_cube_designer.Widget');
    
    openerp.df_bi_cube_designer.Widget = openerp.web.View.extend({
    	
        template: 'template_cube',
    
    /*Creating elements*/           
    /*General view for create elements
     * model: openerp model
     * messg: message to show in dialog header*/
    get_general_view_for_new_elements: function(model, messg, numerical) {

    	var self = this;
        var action_manager = new openerp.web.ActionManager(this);
        var dialog = new openerp.web.Dialog(this, {
        	title: messg,
            width: 800,
            buttons : [
                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
                {text: _t("Save"), click: function() {
                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
                    form_view.do_save(function() {                  
                    	$("#new_tree").removeData();
                    	$("#new_tree").unbind();                    	
                    	self.get_tree_structure();     
                    	
                    	var name = form_view.get_fields_values().name;
                    	var id = form_view.get_selected_ids()[0];                    	
                    	var aux = self.swiching_for_model(model);                    	
                    	
                    	if (aux == 'schema') {
                    		var id_elemento = "#" + aux + '_' + name;
                    	}
                    	else if (aux == 'dimension_usage') {
							var id_dim = form_view.get_fields_values().dimension;
							var id_elemento = 'li[numerical_id='+numerical+'_'+id_dim+'][id$='+id+']';
						}
					    else {							
							var id_elemento = 'li[numerical_id='+numerical+'_'+id+'][id$='+id+']';
						}
                    	self.variable_id_elemento = id_elemento;
                    	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
                    	
                    }).then(function() {
                    	 dialog.close();                    	 
					});                     
                }}
            ]
        }).open();
        
        var view_id = false;
        try {
        	view_id = this.menu_ids[model];        	
		} catch (e) {
			view_id = false;
		}       
        action_manager.appendTo(dialog.$element);
        action_manager.do_action({
            res_model : model,
            res_id: self.process_id,            
            views : [[view_id, 'form']],
            type : 'ir.actions.act_window',
            context : {'js': true},
            flags : {
                search_view: false,
                sidebar : false,
                views_switcher : false,
                action_buttons : false,
                pager: false,
                display_title: false
            }
        });
	},
	
	swiching_for_model : function(model) {
		var modelo_final = '';		
		switch (model) {
		case 'df.bi.schema':modelo_final = 'schema';break;
		case 'df.bi.cube':modelo_final = 'cube';break;
		case 'df.bi.dimension':modelo_final = 'dimension';break;
		case 'df.bi.dimension.usage':modelo_final = 'dimension_usage';break;
		case 'df.bi.hierarchy':modelo_final = 'hierarchy';break;
		case 'df.bi.level':modelo_final = 'level';break;
		case 'df.bi.measure':modelo_final = 'measure';break;		
		}
		return modelo_final;
	},
	/*Sending information to specify cube view depending to which schema it belongs
	* param: schema name for filtering 
	* model: openerp model
    * messg: message to show in dialog header
	*/
    get_name_cube: function(param, numerical) {
    	var self = this;    	
    	return new openerp.web.Model("df.bi.cube").get_func("set_schema")(param).pipe(function(result) {
        	var data_set = result;      
        	var model = "df.bi.cube";
			var messg = _t("Create new cube");
        	self.get_general_view_for_new_elements(model, messg, numerical);   
        });
	},
	/*Sending information to specify dimension view depending to which cube it belongs
	* param: cube name for filtering 
	* model: openerp model
    * messg: message to show in dialog header
	*/
    get_name_dimension: function(param, numerical) {
    	var self = this;    	
    	return new openerp.web.Model("df.bi.dimension.usage").get_func("set_cube")(param).pipe(function(result) {
        	var data_set = result;          	
        	var model = "df.bi.dimension.usage";
			var messg = _t("Create new dimension usage");
        	self.get_general_view_for_new_elements(model, messg,numerical);    
        });
	},
   
    /*Sending information to specify hierarchy view depending to which dimension it belongs
	* param: dimension name for filtering 
	* model: openerp model
    * messg: message to show in dialog header
	*/
    get_name_jerarq: function(param, numerical) {
    	var self = this;    	
    	return new openerp.web.Model("df.bi.hierarchy").get_func("set_dimension")(param).pipe(function(result) {
        	var data_set = result;          	
        	var model = "df.bi.hierarchy";
			var messg = _t("Create new hierarchy");
        	self.get_general_view_for_new_elements(model, messg, numerical);  
        });
	},    
    /*Sending information to specify level view depending to which hierarchy it belongs
	* param: level name for filtering 
	* model: openerp model
    * messg: message to show in dialog header
	*/
    get_name_level: function(param, numerical) {
    	var self = this;    		
    	return new openerp.web.Model("df.bi.level").get_func("set_hierarchy")(param).pipe(function(result) {
        	var data_set = result;          	
        	var model = "df.bi.level";
			var messg = _t("Create new level");
        	self.get_general_view_for_new_elements(model, messg, numerical);  
        });
	},    
    /*Sending information to specify measure view depending to which cube it belongs
	* param: level name for filtering 
	* model: openerp model
    * messg: message to show in dialog header
	*/
    get_name_medidas: function(param, numerical) {
    	var self = this;    	
    	return new openerp.web.Model("df.bi.measure").get_func("set_cube")(param).pipe(function(result) {
        	var data_set = result;          	
        	var model = "df.bi.measure";
			var messg = _t("Create new measure");
        	self.get_general_view_for_new_elements(model, messg, numerical);    
        });
	},
	
	/*Modify elements*/    
    /*General view for modify elements
    * data_set: element id 
    * model: openerp model
    * messg: message to show in dialog header*/
    get_general_view_for_modify: function(data_set, model, mssg, numerical) {    	
    	var id = data_set;
    	id = parseInt(data_set);
    	var self = this;
        var action_manager = new openerp.web.ActionManager(this);
        var dialog = new openerp.web.Dialog(this, {
        	title: mssg,
            width: 800,
            buttons : [
                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
                {text: _t("Save"), click: function() {
                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
                    form_view.do_save(function() {
                    	$("#new_tree").removeData();
                    	$("#new_tree").unbind();
                    	self.get_tree_structure();
                    	
                    	var name = form_view.get_fields_values().name;
                    	var id = form_view.get_selected_ids()[0];                    	
                    	var aux = self.swiching_for_model(model);                    	
                    	
                    	if (aux == 'schema') {
                    		var id_elemento = "#" + aux + '_' + name;
                    	}
                    	else if (aux == 'dimension_usage') {
                    		/*Revisar esta parte de las usages que ta dando bateo*/
							var id_dim = form_view.get_fields_values().dimension;
							var numerical_ok = numerical.split('_')[0] + '_' + numerical.split('_')[1]
							var id_elemento = 'li[numerical_id='+numerical_ok+'_'+id_dim+'][id$='+id+']';
						}
					    else {							
							var id_elemento = 'li[numerical_id='+numerical+'][id$='+id+']';
						}                    	
                    	self.variable_id_elemento = id_elemento;
                    	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
                    	
                    }).then(function() {
                    	 dialog.close();
					});                                
                }}
            ]
        }).open();        
        action_manager.appendTo(dialog.$element);
        action_manager.do_action({
        	
            res_model : model,
            res_id: id,
            views : [[false, 'form']],
            type : 'ir.actions.act_window',            
            flags : {
                search_view: false,
                sidebar : false,
                views_switcher : false,
                action_buttons : false,
                pager: false,
                display_title: false
            }
            
        });
    
	},
    
    /*Catching schemas ids and calling python functions to modify schemas
     * id: id of element clicked
     * data_set: result of python function
     * model: openerp model
     * messg: message to show in dialog header
     * */
    modify_tree_element_schema : function(o) {        
        var self = this;       
        var id = $(o.target).parent().parent().attr("id").split("a_")[1]; 
        var numerical = $(o.target).parent().parent().attr('numerical_id')
        return new openerp.web.Model("df.bi.schema").get_func("modify_schema")(id).pipe(function(result) {
        	var data_set = result;        	
        	var model = "df.bi.schema";
			var mssg = _t("Modify schema");			
        	self.get_general_view_for_modify(data_set, model, mssg, numerical);
        });

    }, 
    /*Catching cubes ids and calling python functions to modify cubes
     * id: id of element clicked
     * data_set: result of python function
     * model: openerp model
     * messg: message to show in dialog header*/
    modify_tree_element_cube : function(o) {        
        var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().attr('numerical_id'); 
        return new openerp.web.Model("df.bi.cube").get_func("modify_cube")(id).pipe(function(result) {
        	var data_set = result;
        	var model = "df.bi.cube";
			var mssg = _t("Modify cube");			       
        	self.get_general_view_for_modify(data_set, model, mssg, numerical);
        });

    }, 
    /*Catching dimensions ids and calling python functions to modify dimensions
     * id: id of element clicked
     * data_set: result of python function
     * model: openerp model
     * messg: message to show in dialog header*/
    modify_tree_element_dimension : function(o) {        
        var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().attr('numerical_id');
        var model = "df.bi.dimension.usage";
		var mssg = _t("Modify dimension");
    	self.get_general_view_for_modify(id, model, mssg, numerical);

    }, 
    /*Catching hierarchy ids and calling python functions to modify hierarchy
     * id: id of element clicked
     * data_set: result of python function
     * model: openerp model
     * messg: message to show in dialog header*/
    modify_tree_element_hierarchy : function(o) {        
        var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().attr('numerical_id');
        return new openerp.web.Model("df.bi.hierarchy").get_func("modify_hierarchy")(id).pipe(function(result) {
        	var data_set = result;        	
        	var model = "df.bi.hierarchy";
			var mssg = _t("Modify hierarchy");
        	self.get_general_view_for_modify(data_set, model, mssg, numerical);
            
        });

    }, 
    /*Catching levels ids and calling python functions to modify levels
     * id: id of element clicked
     * data_set: result of python function
     * model: openerp model
     * messg: message to show in dialog header*/
    modify_tree_element_level : function(o) {        
        var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().attr('numerical_id');
        return new openerp.web.Model("df.bi.level").get_func("modify_level")(id).pipe(function(result) {
        	var data_set = result;        	
        	var model = "df.bi.level";
			var mssg = _t("Modify level");
        	self.get_general_view_for_modify(data_set, model, mssg, numerical);  	
            
        });

    },    
    /*Catching measures ids and calling python functions to modify measures
     * id: id of element clicked
     * data_set: result of python function
     * model: openerp model
     * messg: message to show in dialog header*/
    modify_tree_element_measure : function(o) {        
        var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().attr('numerical_id');
        return new openerp.web.Model("df.bi.measure").get_func("modify_measure")(id).pipe(function(result) {
        	var data_set = result;        	
        	var model = "df.bi.measure";
			var mssg = _t("Modify measure");
        	self.get_general_view_for_modify(data_set, model, mssg, numerical);
        });
    }, 
    
    /*Deleting elements*/
    /*Delete schema*/
    delete_tree_element_schema: function(o) {
    	var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];  
        var numerical = $(o.target).parent().parent().parent().parent().attr('id');
        var texto = _t("Are you sure you want to delete this item ?");
        var confirmar = confirm(texto);
        if(confirmar)
        	return new openerp.web.Model("df.bi.schema").get_func("delete_schema")(id).pipe(function(result) {
            	var data_set = result;
            	$("#new_tree").html("");
            	$.jstree._reference("#new_tree").destroy();
            	self.get_tree_structure();
            	
            	var id_elemento = '#' + numerical;
            	self.variable_id_elemento = id_elemento;
            	
            });
	},
	/*Delete cube*/
	delete_tree_element_cube: function(o) {
    	var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().parent().parent().attr('numerical_id');
        var texto = _t("Are you sure you want to delete this item ?");
        var confirmar = confirm(texto);
        if(confirmar)
        	return new openerp.web.Model("df.bi.cube").get_func("delete_cube")(id).pipe(function(result) {
            	var data_set = result;
            	$("#new_tree").html("");
            	$.jstree._reference("#new_tree").destroy();
            	self.get_tree_structure();
            	
            	var id_elemento = 'li[numerical_id='+numerical+'][id=cubes]';
            	self.variable_id_elemento = id_elemento;
            	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
            });
	},
	/*Delete dimension*/
	delete_tree_element_dimension: function(o) {
    	var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().parent().parent().attr('numerical_id');
        /*var n = id.indexOf("000000");
        if(n != -1)
        	id = id.split('000000')[1];*/
        var texto = _t("Are you sure you want to delete this item ?");
        var confirmar = confirm(texto);
        if(confirmar)
        	return new openerp.web.Model("df.bi.dimension.usage").get_func("delete_dimension_usage")(id).pipe(function(result) {
            	var data_set = result;
            	$("#new_tree").html("");
            	$.jstree._reference("#new_tree").destroy();
            	self.get_tree_structure();
            	
            	var id_elemento = 'li[numerical_id='+numerical+'][id=dimensions]';            	
            	self.variable_id_elemento = id_elemento;
            	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
            });
	},
	/*Delete hierarchy*/
	delete_tree_element_hierarchy: function(o) {
    	var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().parent().parent().attr('numerical_id');
        var texto = _t("Are you sure you want to delete this item ?");
        var confirmar = confirm(texto);
        if(confirmar)
        	return new openerp.web.Model("df.bi.hierarchy").get_func("delete_hierarchy")(id).pipe(function(result) {
            	var data_set = result;
            	$("#new_tree").html("");
            	$.jstree._reference("#new_tree").destroy();
            	self.get_tree_structure();
            	
            	var id_elemento = 'li[numerical_id='+numerical+'][id=hierarchys]';
            	self.variable_id_elemento = id_elemento;
            	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
            });
	},
	/*Delete level*/
	delete_tree_element_level: function(o) {
    	var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().parent().parent().attr('numerical_id');
        var texto = _t("Are you sure you want to delete this item ?");
        var confirmar = confirm(texto);
        if(confirmar)
        	return new openerp.web.Model("df.bi.level").get_func("delete_level")(id).pipe(function(result) {
            	var data_set = result;
            	$("#new_tree").html("");
            	$.jstree._reference("#new_tree").destroy();
            	self.get_tree_structure();
            	
            	var id_elemento = 'li[numerical_id='+numerical+'][id=levels]';            	
            	self.variable_id_elemento = id_elemento;
            	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
            });
	},
	/*Delete measure*/
	delete_tree_element_measure: function(o) {
    	var self = this; 
        var id = $(o.target).parent().parent().attr("id").split("_")[1];
        var numerical = $(o.target).parent().parent().parent().parent().attr('numerical_id');
        var texto = _t("Are you sure you want to delete this item ?")
        var confirmar = confirm(texto);
        if(confirmar)
        	return new openerp.web.Model("df.bi.measure").get_func("delete_measure")(id).pipe(function(result) {
            	var data_set = result;
            	$("#new_tree").html("");
            	$.jstree._reference("#new_tree").destroy();
            	self.get_tree_structure();
            	
            	var id_elemento = 'li[numerical_id='+numerical+'][id=measures_cd]';
            	self.variable_id_elemento = id_elemento;
            	$.when(new openerp.web.Model("df.bi.user.data").get_func("create_data")({'last_designer_node':id_elemento}));
            });
	},
	
	/*Calls python function that returns a string that contains the html for jstree*/	
	get_tree_structure : function() {        
        var self = this;
        return new openerp.web.Model("df.bi.schema").get_func("get_tree")().pipe(function(result) {
            self.tree_new(result);    
        });
    }, 
    
    /*Functions in charge to paint the tree
    * result: string that contains html for jstree data*/   
	tree_new: function(result) {		
		var data = result;		
		var self = this;
		$.jstree._themes = "/df_bi_cube_designer/static/lib/themes/";
		var mytree = $("#new_tree").bind("loaded.jstree", function(event, data) {
			
			/*Adding create buttons*/			
			$("#schemas_add").attr('title', _t('Add new schema'));
			
			$("div[class^=cube_add]").each(function(index){
				$(this).attr('title', _t('Add new cube'));
			});
			
			$("div[class^=dimension_add]").each(function(index){
				$(this).attr('title', _t('Add new dimension'));
			});
			
			$("div[class^=jerarq_add]").each(function(index){
				$(this).attr('title', _t('Add new hierarchy'));
			});
			
			$("div[class^=level_add]").each(function(index){
				$(this).attr('title', _t('Add new level'));
			});
			
			$("div[class^=meas_add]").each(function(index){
				$(this).attr('title', _t('Add new measure'));
			});			
			
			/*Adding edit and delete buttons*/
			$("div[class^=edit]").each(function(index){
				$(this).attr('title', _t('Edit'));
			});
			$("div[class^=delete]").each(function(index){
				$(this).attr('title', _t('Delete'));
			});
			
			$('.jstree-apple a')
			.mouseenter(function(e){
				var $target = $(e.target);
					$target.css('background-color', '#C8DFFF');
					$target.next().css('background-color', '#C8DFFF');
			}).mouseout(function(e){
				var $target2 = $(e.target);
				$target2.css('background-color', 'transparent');
				$target2.next().css('background-color', 'transparent');
			});	
			
			
			$("div[id$='_add']")
			.mouseenter(function(e){				
				var $target = $(e.target);
					$target.css('background-color', '#C8DFFF');
					$target.prev().css('background-color', '#C8DFFF');
			}).mouseout(function(e){
				var $target2 = $(e.target);
				$target2.prev().css('background-color', 'transparent');
				$target2.css('background-color', 'transparent');
			});	
			
			$("#ed-container>div")
			.mouseenter(function(e){				
				var $target = $(e.target);
					$target.parent().css('background-color', '#C8DFFF');
					$target.parent().prev().css('background-color', '#C8DFFF');
			}).mouseout(function(e){
				var $target2 = $(e.target);
				$target2.parent().prev().css('background-color', 'transparent');
				$target2.parent().css('background-color', 'transparent');
			});			
		    	
		    /*Bindings events to create elements*/
			$('[clic = "esq_add"]').click(function() {
				model = "df.bi.schema";
				messg = _t("Create new schema");
				self.get_general_view_for_new_elements(model, messg);
			});
			
			$('[clic = "cub_add"]').click(function(e) {				
				var param = $(e.target).attr("class").split("--")[1]
				var numerical = $(e.target).parent().attr('numerical_id')				
				self.get_name_cube(param, numerical);
			})
			$('[clic = "dim_add"]').click(function(e) {
				var param = $(e.target).attr("class").split("--")[1]
				var numerical = $(e.target).parent().attr('numerical_id')		
				self.get_name_dimension(param, numerical)
			})
			
			$('[clic = "level_add"]').click(function(e) {
				var param = $(e.target).attr("class").split("--")[1]
				var numerical = $(e.target).parent().attr('numerical_id')		
				self.get_name_level(param, numerical)
			})
			$('[clic = "meas_add"]').click(function(e) {
				var param = $(e.target).attr("class").split("--")[1]
				var numerical = $(e.target).parent().attr('numerical_id')		
				self.get_name_medidas(param, numerical)
			})
			
			$('[clic = "jerarq_add"]').click(function(e) {
				var param = $(e.target).attr("class").split("--")[1]
				var numerical = $(e.target).parent().attr('numerical_id')		
				self.get_name_jerarq(param, numerical)
			})
			
			/*Bindings events edit and delete element*/
			$(".edit_schema", self.$element).click(_.bind(self.modify_tree_element_schema, self));
			$(".delete_schema", self.$element).click(_.bind(self.delete_tree_element_schema, self));
			
			$(".edit_cube", self.$element).click(_.bind(self.modify_tree_element_cube, self));
			$(".delete_cube", self.$element).click(_.bind(self.delete_tree_element_cube, self));
			
			$(".edit_dimension", self.$element).click(_.bind(self.modify_tree_element_dimension, self));
			$(".delete_dimension", self.$element).click(_.bind(self.delete_tree_element_dimension, self));
			
			$(".edit_hierarchy", self.$element).click(_.bind(self.modify_tree_element_hierarchy, self));
			$(".delete_hierarchy", self.$element).click(_.bind(self.delete_tree_element_hierarchy, self));
			
			$(".edit_level", self.$element).click(_.bind(self.modify_tree_element_level, self));
			$(".delete_level", self.$element).click(_.bind(self.delete_tree_element_level, self));
			
			$(".edit_measure", self.$element).click(_.bind(self.modify_tree_element_measure, self));
			$(".delete_measure", self.$element).click(_.bind(self.delete_tree_element_measure, self));
			
			}).bind("select_node.jstree", function (event, data) {
			    $.jstree._reference(data.inst.get_container()).refresh(); 
			}).bind("refresh.jstree", function (event, data) {
				
			    
			/*Jstree definition parameters*/    
			}).jstree({ 
			/*"core" : { "initially_open" : ["schemas"],
                "open_parents" : ["schemas"]},*/
			"html_data" : {
				"data" : data},
				"plugins" : [ "themes", "html_data", "types" ],
				"themes" : {"theme" : "apple",},	
				"types":{
					"types":{
						"file":{
							"icon": "../src/img/file.png"
						}
					}
				},
		});
	    var tree = $("#new_tree");
	    tree.bind("loaded.jstree", function (event, data) {
	    	if (self.variable_id_elemento) {
	    		
	    		var aux = self.variable_id_elemento;		    	
		    	var $node = $(aux);
		    	if (!$node.hasClass('jstree-leaf')) {
		    		data.inst.open_node($(aux));
				}
		    	else{
		    		$parent = data.inst._get_parent($node);
		    		data.inst.open_node($parent);
		    	}
				
			}
	    	else{
		    	$.when(new openerp.web.Model("df.bi.user.data").get_func("read_data")()).then(function(result) {
		    		var aux = result;	
		    		console.log(result);
			    	var $node = $(aux);
			    	if (!$node.hasClass('jstree-leaf')) {
			    		data.inst.open_node($(aux));
					}
			    	else{
			    		$parent = data.inst._get_parent($node);
			    		data.inst.open_node($parent);
			    	}
		    		
		        });	
	    	}
	    });
	},
	
	start: function() {  
		var self = this;
		this.get_tree_structure();	
		this.menu_ids = "";
		$.when(new openerp.web.Model("df.bi.schema").get_func("get_menus_ids")().pipe(function(result){			
            self.menu_ids = result;
        }));
		
    },    
   
    init: function (parent) {
    	this._super(parent);
    	 
    }
	
    });	
    
};


