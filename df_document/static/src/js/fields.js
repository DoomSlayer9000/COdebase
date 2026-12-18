openerp.df_document = function (openerp) {
 var session = openerp;
 var _t = openerp.web._t,
  _lt = openerp.web._lt;
 var QWeb = openerp.web.qweb;
 var flag_hide = true;
 var _lt = openerp.web._lt;
 var user_name = null;
    openerp.web.form.FieldSelectFolder = openerp.web.form.Field.extend({
    	template: 'FieldSelectFolder',
	    init: function(view, node) {
	        this._super(view, node);
	        this.iframe = this.element_id + '_iframe';
	        this.binary_value = false;
	    },
	    start: function() {
	        this._super.apply(this, arguments);
	        this.$element.find('input.oe-binary-file').click(this.on_file_click);
	        this.$element.find('input.oe-binary-file').change(this.on_file_change);	        
	    },
	    
	    on_file_click: function(e) {
	    	alert('No records selected ! You can only attach to existing record.');
	    },
	    on_file_change: function(e) {
	        // TODO: on modern browsers, we could directly read the file locally on client ready to be used on image cropper
	        // http://www.html5rocks.com/tutorials/file/dndfiles/
	        // http://deepliquid.com/projects/Jcrop/demos.php?demo=handler
	        window[this.iframe] = this.on_file_uploaded;
	        if ($(e.target).val() != '') {
	            this.$element.find('form.oe-binary-form input[name=session_id]').val(this.session.session_id);
	            this.$element.find('form.oe-binary-form').submit();
	            this.$element.find('.oe-binary-progress').show();
	            this.$element.find('.oe-binary').hide();
	        }
	    },
	    set_filename: function(value) {
	        var filename = this.node.attrs.filename;
	        if (this.view.fields[filename]) {
	            this.view.fields[filename].set_value(value);
	            this.view.fields[filename].on_ui_change();
	        }
	    }
	});
    
    openerp.web.form.widgets.add('selectfolder','openerp.web.form.FieldSelectFolder');
    
    openerp.web.client_actions.add('df.document.selectedlist', 'openerp.web.form.SelectCreatePopupAttachment');
    openerp.web.form.SelectCreatePopupAttachment = openerp.web.form.SelectCreatePopup.extend(/** @lends openerp.web.form.SelectCreatePopup# */{
        template: "SelectCreatePopup",
        /**
         * options:
         * - initial_ids
         * - initial_view: form or search (default search)
         * - disable_multiple_selection
         * - alternative_form_view
         * - create_function (defaults to a naive saving behavior)
         * - parent_view
         * - child_name
         * - form_view_options
         * - list_view_options
         * - read_function
         */
        select_element: function(model, options, domain, context) {
	        var self = this;
	        this.model = model;
	        this.domain = domain || [];
	        this.context = context || {};
	        this.options = _.defaults(options || {}, {"initial_view": "search", "create_function": function() {
	            return self.create_row.apply(self, arguments);
	        }, read_function: null});
	        this.initial_ids = this.options.initial_ids;
	        this.created_elements = [];
	        this.render_element();
	        openerp.web.form.dialog(this.$element, {
	            close: function() {
	                //self.check_exit();
	            },
	            title: options.title || ""
	        });
	        this.start();
    },
        
    });
    
    
    openerp.web.form.SidebarAttachments.include({
        on_attachments_loaded: function(attachments) {
    	this.attachments = attachments;
    	this.$div.html(QWeb.render('FormView.sidebar.attachments', this));
    	if((this.view.dataset.model == 'df.document.support')||(this.view.dataset.model == 'document.directory')||
				(this.view.dataset.model == 'df.document.type')||(this.view.dataset.model == 'df.document.classification')||
				(this.view.dataset.model == 'df.document.channel')||(this.view.dataset.model == 'fetchmail.server')||
				(this.view.dataset.model == 'df.document.procedence')||(this.view.dataset.model == 'ir.mail_server')||
				(this.view.dataset.model == 'df.document.tprocedence'))        
        $('.oe_sidebar_attachments').hide()
        if ((this.view.dataset.model == 'ir.attachment') ||
        		(this.view.dataset.model == 'df.document.administrative')){
        	this.$element.find('.oe-binary-file').show();
        	this.$element.find('.oe-binary-file').change(this.on_attachment_changed);
        }
        else{
        	this.$element.find('.oe_button').click(this.on_btn_add_click);
        	this.$element.find('.oe-binary-file').hide();        	
        }
        this.$element.find('.oe-sidebar-attachment-delete').click(this.on_attachment_delete);
         
        },

        do_update: function() {
        	if ((this.view.dataset.model == 'ir.attachment') ||
            		(this.view.dataset.model == 'df.document.administrative')){
	        	if (!this.view.datarecord.id) {
	                this.on_attachments_loaded([]);
	            } else {
	                (new openerp.web.DataSetSearch(
	                    this, 'ir.attachment', this.view.dataset.get_context(),
	                    [
	                        ['res_model', '=', this.view.dataset.model],
	                        ['res_id', '=', this.view.datarecord.id],
	                        ['type', 'in', ['binary', 'url']]
	                    ])).read_slice(['name', 'url', 'type'], {}).then(this.on_attachments_loaded);
	            }
        	}
        	else{
	        	//Implementar para los adjuntos
	            if (!this.view.datarecord.id) {
	                this.on_attachments_loaded([]);
	            } else {
	                (new openerp.web.DataSetSearch(
	                    this, 'df.document.attachment', this.view.dataset.get_context(),
	                    [
	                        ['res_model', '=', this.view.dataset.model],
	                        ['res_id', '=', this.view.datarecord.id]
	                        //['type', 'in', ['binary', 'url']]
	                    ])).read_slice(['name', 'url', 'ir_attachment_id'], {}).then(this.on_attachments_loaded);
	            }
        	}
          
        },
        on_attachment_delete: function(e) {
        	var self = this, $e = $(e.currentTarget);
            var name = _.str.trim($e.parent().find('a.oe-sidebar-attachments-link').text());
        	if ((this.view.dataset.model == 'ir.attachment') ||
            		(this.view.dataset.model == 'df.document.administrative')){
	            if (confirm(_.str.sprintf(_t("Do you really want to delete the attachment %s?"), name))) {
	                this.rpc('/web/dataset/unlink', {
	                    model: 'ir.attachment',
	                    ids: [parseInt($e.attr('data-id'))]
	                }, function(r) {
	                    $e.parent().remove();
	                    self.do_update();
	                    self.do_notify(
	                        _t("Delete an attachment"),
	                        _.str.sprintf(_t("The attachment '%s' has been deleted"), name));
	                });
	            }
            }
        	else{
	            if (confirm(_.str.sprintf(_t("Do you really want to delete the attachment %s?"), name))) {
	                this.rpc('/web/dataset/unlink', {
	                    model: 'df.document.attachment',
	                    ids: [parseInt($e.attr('data-id'))]
	                }, function(r) {
	                    $e.parent().remove();
	                    self.do_update();
	                    self.do_notify(
	                        _t("Delete an attachment"),
	                        _.str.sprintf(_t("The attachment '%s' has been deleted"), name));
	                });
	            }
        	}
            
        },
        on_btn_add_click: function(e){
        	var self=this;
        	var attachment_ids = [];
        	_.each(this.attachments, function(item){
        		attachment_ids.push(item.ir_attachment_id[0]);
        		
        	})
        	var pop = new openerp.web.form.SelectCreatePopupAttachment(this);
            pop.select_element(
                'ir.attachment',
                {
                	title:  _t("Add or Create Attachment(s)")
                },
                new openerp.web.CompoundDomain(["!",['id', 'in', attachment_ids]]),
                {}
            );
            pop.on_select_elements.add(function(element_ids) {
            	if (!self.view.datarecord.id)
 	             	self.do_warn(_t("Warning"), _t("Could not add attachments to a record has not been created "));
            	else{
	 	            self.rpc("/df_document/binary/upload_attachment", {
	                    res_model: self.view.dataset.model,
	                    res_id: self.view.datarecord.id,
	                    element_ids: element_ids
	                }, function(result) {
	                	self.do_update();                    
	                });
            	}
            });
        }
    });
    
    /*session.web.Sidebar.include( {

	on_item_action_clicked : function(item) {
	   var self = this;
	   self.widget_parent.sidebar_context().then(
	     function(context) {
	      var ids = self.widget_parent.get_selected_ids();
	      if (ids.length == 0) {
	    	  for(item in self.items){
	    	  }
	       // TODO: make prettier warning?
	       $("<div />").text(
	         _t("You must choose at least one record."))
	         .dialog( {
	          title : _t("Warning"),
	          modal : true
	         });
	       return false;
	      }
	      var additional_context = _.extend( {
	       active_id : ids[0],
	       active_ids : ids,
	       active_model : self.widget_parent.dataset.model
	      }, self.widget_parent.dataset.context);
	
	      self.rpc("/web/action/load", {
	       action_id : item.action.id,
	       context : additional_context
	      }, function(result) {
	       result.result.context = _.extend(
	         result.result.context || {},
	         additional_context);
	       result.result.flags = result.result.flags || {};
	       result.result.flags.new_window = true;
	       self.do_action(result.result, function() {
	        // reload view
	        self.widget_parent.reload();
	       });
	      });
	     });
	  }
	 });*/
    openerp.web.FormView.include({
    	init_view: function() {
        if (this.embedded_view) {
            var def = $.Deferred().then(this.on_loaded);
            var self = this;
            $.async_when().then(function() {def.resolve(self.embedded_view);});
            return def.promise();
        } else {
            var context = new openerp.web.CompoundContext(this.dataset.get_context());            
            context.add({'selected_id':this.get_selected_ids()[0]});            
            return this.rpc("/web/view/load", {
                "model": this.model,
                "view_id": this.view_id,
                "view_type": "form",
                toolbar: this.options.sidebar,
                context: context
                }, this.on_loaded);
        }
    },
    });
    openerp.web.form.FieldBinary.include({
    	on_save_as: function() {
        $.blockUI();
        this.session.get_file({
            url: '/df_document/binary/saveas_ajax',
            data: {data: JSON.stringify({
                model: this.view.dataset.model,
                id: (this.view.datarecord.id || ''),
                field: this.name,
                filename_field: (this.node.attrs.filename || ''),
                context: this.view.dataset.get_context()
            })},
            complete: $.unblockUI,
            error: function(error){
            	self.do_warn(_t("Error"), _t("No content found for field"));
            }
        });
    }
    })
    
    
   	 
openerp.web.client_actions.add('action.example', 'openerp.df_document.Action');
openerp.df_document.Action = openerp.web.Widget.extend({
            template: 'template_example',
            init: function(parent) {
        		this._super(parent);
   		},
   		
   		start: function() {
   			var self = this;
   			user_name = this.session.username;
   			self.get_data();	
   		},
   		
   		/********************* METODO QUE DEVUELVE LOS DIRECTORIOS **********************/
   		get_data: function() {
   			id_file = null;
   			current_dossier = null;
   			var self = this;
   			var directory = new openerp.web.Model("document.directory").get_func("get_directories")().pipe(function(result) {
   				self.build_tree(result);			
   			});
   		},
   		
   		/********************* CONSTRUIR EL ARBOL **********************/
   		build_tree : function(result) {
   		   	var self = this;
   		    var data = result; 
   		    tree = $('#left-content');
   		    $('#left-content').html(''); 
   		    $.jstree._themes = "/df_document/static/lib/themes/"; 
   		    $('#left-content').jstree({  
   			    "core" : {}, 
   			    "html_data" : {"data" : data}, 
   			    "themes" : { 
   	                "theme" : "apple", 
   	                "dots" : true, 
   	                "icons" : true, 
   	               /* "url": "/df_document/static/lib/themes/apple/style.css",*/
   	            }, 
   	            "types" : {
   					"types" : {
   						"file" : {
   							"select_node" : true,
   							"start_drag" : false,
   							"icon" : {"image" : "/df_document/static/src/img/file.png" },
   							"valid_children" : [],
   						},
   					}
   				},
   				 "checkbox": {
   			          /*  "two_state": true,
   			            "checked_parent_open": true,*/
   			    },
   				 
               "plugins" : ["themes","html_data","types","ui","contextmenu", "sort", "search","checkbox"], 
   	     	});
   		    
   		    $(document).ready(function(){
   			});
   		     
   	    	$('#lc-scrollbar').tinyscrollbar();
   	    	/*$('#lc-scrollbar').scroll = $('#lc-scrollbar').maxscroll;*/
   			   // $('#lc-scrollbar-content-df').perfectScrollbar();
       	
   		    $("#clear_wastebasket").click(function (){
   	    		self.clear_wastebasket();
   	    		self.tinyscrollbar_update();
   		    });
   		    
   		    $("#hide_wastebasket").click(function (){
   		    	if(!flag_hide){
   		    		$("#hide_wastebasket").removeClass("hide_clicked");
   		    		self.hide_wastebasket();
   		    	}
   		    	else{
   		    		$("#hide_wastebasket").addClass("hide_clicked");
   		    		self.show_wastebasket();
   		    		self.tinyscrollbar_update();
   		    	}
   		    });
   		    
   		    /********************* EVENTOS ***********************************/
   		    /*********** (EVENTO) REALIZAR BUSQUEDA *****************/
   		    $("#search").click(function () {
   		    	var search = $("#sdsearch :input").val();
   		    	if( $("#sdsearch :input").val() == "" ||  $("#sdsearch :input").val() == "Type any text to search" ||  $("#sdsearch :input").val() == "Search")
   		    		{
   		    			$("#sdsearch :input").val("Type any text to search");
   		    			//jAlert(_t("Type any text to search"));
   		    		}
   		    	else{
   		    			tree.jstree("search",search);
   		    			self.wastebasket(search,"search",null);
   		    			self.tinyscrollbar_update();
   		    		}
   		    });
   		    
   		    /*********** (EVENTO) LIMPIAR BUSQUEDA *****************/
   		    $("#clear").click(function () {
   		    	 tree.jstree("clear_search");
   		    	 $("#sdsearch :input").val("");
   		    });
   		    tree.bind("search.jstree", function (e, data) {
   		    	if(data.rslt.nodes.length == 0){
   		    		jAlert(_t("No found results matching '" + data.rslt.str + "'."));
   		    	}
   		    });
   		    
   		    /*********** (EVENTO) CARGAR ARBOL CON LOS NODOS ABIERTOS *****************/
   		    tree.bind("loaded.jstree", function (event, data) {
   		    	tree.jstree("open_all");
   		    	$("#sdsearch :input").val("Search");
   		    });
   		    
   /************************ (EVENTO) ICONOS ELIMINAR O EDITAR DOC-EXP *****************/
   		    tree.bind("click", function (e, data) {
   		    	if(e.originalEvent.target.className == "delete" || e.originalEvent.target.className == "edit"){
   		    		
   		    		/*********** ELIMINAR O EDITAR (CARPETA) *****************/
   			    	if(e.originalEvent.target.attributes.rel.value == "dossier"){
   			    		
   			    		/*********** EDITAR (CARPETA) *****************/
   			    		if(e.originalEvent.target.className == "edit"){
   				    		var o = new openerp.web.Model("document.directory").get_func("get_id_home")().pipe(function(result) {
   							            if(parseInt(e.originalEvent.target.id) == result){
   										   	jAlert(_t("This dossier can't be edited."));
   									    }
   									    else{
   										    self.edit_dossier(e.originalEvent.target.id);
   										    tree.jstree("refresh");
   									    }
   						            });
   			    		}
   			    		/*********** ELIMINAR (CARPETA) *****************/
   				    	else if (e.originalEvent.target.className == "delete"){
   				    		var o1 = new openerp.web.Model("document.directory").get_func("get_id_home")().pipe(function(result) {
   				    			if(e.originalEvent.target.attributes.id.value == result){
   				    						jAlert(_t("This dossier can't be deleted."));
   				    					}
   				    					else{
   				    						jConfirm(_t("Do you really want to remove this dossier?"), "Actualidad jQuery", function(r) {  
   				    						    if(r) {  
   				    						    	self.delete_dossier(e.originalEvent.target.attributes.id.value);
   				    						    	self.wastebasket(e.originalEvent.target.attributes.id.value,"dossier","delete");
   												    tree.jstree("refresh");
   				    						    }
   				    						}); 
   				    					}
   				    			});
   				    	}
   			    	}
   			    	/*********** ELIMINAR O EDITAR (DOCUMENTO) *****************/
   			    	else if(e.originalEvent.target.attributes.rel.value == "document"){
   			    		
   			    		/*********** EDITAR (DOCUMENTO) *****************/
   			    		if(e.originalEvent.target.className == "edit"){
   			    			 self.open_file(e.originalEvent.target.id);
   			    			 tree.jstree("refresh");
   			    		}
   			    		/*********** ELIMINAR (DOCUMENTO) *****************/
   				    	else if (e.originalEvent.target.className == "delete"){
   				    		jConfirm(_t("Do you really want to remove this document?"), "Actualidad jQuery", function(r) {  
       						    if(r) {  
       						    	 ids_file = new Array();
   					    			 ids_file[0] = e.originalEvent.target.id;
   					    			 console.log(ids_file)
   						    		 self.delete_document(ids_file);
   						    		 self.wastebasket((e.originalEvent.target.id*1),"document","delete");
   						    		 tree.jstree("refresh");
       						    }
       						}); 
   				    	}
   			    	}
   		    	}
   		    	
   	    	});

   		    /********************* (EVENTO) SELECCIONAR ALGUN NODO DEL ARBOL **********************/
   		    tree.bind("select_node.jstree", function (e, data) {
   		    	 checked_nodes = new Array();
   		    	 $(".jstree-checked").each(function(i, element){
   		    		 if($(element).attr("rel") == "file"){
   		    			 checked_nodes.push($(element).attr("id"));
   		    		 }
   		    	 }); 

   	    		 var type_node = data.rslt.obj[0].attributes.rel.nodeValue;
   		    	 if(type_node != ""){
   					 if(type_node == "file"){
   						 id_file = data.rslt.obj.attr("id");
   						 current_dossier = null;
   					 }
   					 else if(type_node == "node"){
   						 current_dossier = data.rslt.obj.attr("id");
   						 id_file = null;
   					 }
   					 else{
   						 current_dossier = null;
   						 id_file = null;
   					 } 
   		    	 }
   			});
   		    
   		    /********************* (EVENTO) DOBLE CLICK SOBRE ALGUN DOCUMENTO**********************/
   		    tree.bind("dblclick", function (e, data) {
   		    	 if(e.target.parentNode.classList[0] != ""){
   					 if(e.target.parentNode.classList[0] == "df_file"){
   						 id_file = e.target.parentElement.id;
   						 new openerp.web.Model("document.directory").get_func("parent_id_by_doc")(parseInt(id_file)).pipe(function(result) {
   				            	current_dossier = result;
   				            	self.open_file(id_file);
   		            	 });
   					 }
   					 else
   						 current_dossier = e.target.parentElement.id;
   		    	 }
               });
   		    
   		    /********************* (EVENTO) CREAR UNA CARPETA **********************/
   		    $("#create-dossier").bind("click", function (e, data) {
   			    self.create_dossier();
   		    });
   			   
   		    /********************* (EVENTO) EDITAR UNA CARPETA **********************/
   		    $("#edit-dossier").bind("click", function (e, data) {  	
   		    	if(current_dossier == null){
   		    		jAlert(_t("Select any dossier."));
   		    	}
   		    	else{
   		    		var o = new openerp.web.Model("document.directory").get_func("get_id_home")().pipe(function(result) {
   				            if(parseInt(current_dossier) == result){
   							   	jAlert(_t("This dossier can't be edited."));
   						    }
   						    else{
   							    self.edit_dossier(current_dossier);
   							    current_dossier = null;
   							    tree.jstree("refresh");
   						    }
   		            });
   			    }
   		    });
   			
   		    /********************* (EVENTO) ELIMINAR UNA CARPETA **********************/
   		    $("#delete-dossier").bind("click", function (e, data) {
   			    if(current_dossier == null){
   			   		jAlert(_t("Select any dossier."));
   			    }
   			    else{
   			    	var o = new openerp.web.Model("document.directory").get_func("get_id_home")().pipe(function(result) {
   					    if(current_dossier == result){
   						   	jAlert(_t("This dossier can't be deleted."));
   					    }
   					    else{
   					    	jConfirm(_t("Do you really want to remove this dossier?"), "Actualidad jQuery", function(r) {  
       						    if(r) {  
       						    	self.delete_dossier(current_dossier);
       						    	self.wastebasket(current_dossier,"dossier","delete");
       							    tree.jstree("refresh");
       						    }
       						}); 
   					    }
   				    });
   			    }
   		    });

   		    /********************* (EVENTO) CREAR UN DOCUMENTO **********************/
   		    $("#create-document").bind("click", function (e, data) {
   			    if(current_dossier == null){
   			   		jAlert(_t("Select any dossier."));
   			    }
   			    else
   				    self.create_document(current_dossier);
   		    });
   		    
   		    /********************* (EVENTO) EDITAR UN DOCUMENTO **********************/
   		    $("#edit-document").bind("click", function (e, data) {
   			    if(id_file == null){
   			   		jAlert(_t("Select any document."));
   			    }
   			    else{
   				    self.open_file(id_file, current_dossier);
   				    id_file = null;
   	     	    }
   		    });
   		    
   		    /********************* (EVENTO) ELIMINAR UN DOCUMENTO **********************/
   		    $("#delete-document").bind("click", function (e, data) {
   		    	if(id_file == null){
   			   		jAlert(_t("Select any document."));
   			    }
   			    else{
   			    	jConfirm(_t("Do you really want to remove this document?"), "Actualidad jQuery", function(r) {  
   					    if(r) {  
   					    	self.unbind_element();
   					    	ids_file = new Array();
   					    	ids_file[0] = id_file;
   						    self.delete_document(ids_file);
   						    self.wastebasket(id_file,"document","delete");
   					    }
   					}); 
   			    }
   		    });
   	    }, 

   	   /********************* (FUNCION) CREAR UNA CARPETA **********************/
   	    create_dossier: function() {
   	    	var self = this;
   	        var action_manager = new openerp.web.ActionManager(this);
   	        var dialog = new openerp.web.Dialog(this, {
   	        	title: _t('Dossier'),
   	            width: 800,
   	            heigth: 400,
   	            buttons : [	                
   	                {text: _t("Save"), click: function() {
   	                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
   	                    form_view.do_save(function(result) {
   	                    	self.wastebasket(result.result,"dossier","create");
   	                    	tree.removeData();
   	                    	self.unbind_element();
      	                    	self.get_data();
   	                    }).then(function() {
   	                    	 dialog.close();
   						});                                     
   	                }},
   	                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
   	            ]
   	        }).open();
   	        action_manager.appendTo(dialog.$element);
   	        action_manager.do_action({
   	            res_model : 'document.directory',
   	            views : [[false, 'form']],
   	            target: "current",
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
   	    
   	    /********************* (FUNCION) EDITAR UNA CARPETA **********************/
   	    edit_dossier: function(current_dossier) {
   	    	var self = this;
   	        var action_manager = new openerp.web.ActionManager(this);
   	        var dialog = new openerp.web.Dialog(this, {
   	        	title: _t('Dossier'),
   	            width: 800,
   	            heigth: 400,
   	            buttons : [
   	                       {text: _t("Save"), click: function() {
   	   	                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
   	   	                    form_view.do_save(function() {
   	   	                    		self.wastebasket(current_dossier,"dossier","edit");
   	   	                    		tree.removeData();
   		   				    		self.unbind_element();	
   		   				    		self.get_data();	   	                    	
   	   	                    }).then(function() {
   	   	                    	 dialog.close();
   	   						});                                     
   	   	                	}},
   	   	                	{text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},            
   	            ]
   	        }).open();
   	        action_manager.appendTo(dialog.$element);
   	        action_manager.do_action({
   	            res_model : 'document.directory',
   	            views : [[false, 'form']],
   	            res_id: parseInt(current_dossier),
   	            target: "current",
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
   	    
   	    /********************* (FUNCION) ELIMINAR UNA CARPETA **********************/
   	    delete_dossier: function(dossier) {
   	    	var self = this;
   	    	new openerp.web.Model("document.directory").get_func("unlink")(parseInt(dossier)).pipe(function() {
   	    		current_dossier= null;
   	    		tree.removeData();
   	    		self.unbind_element();
                  	self.get_data();
   	    	});
   	    },
   	    
   	    /********************* (FUNCION) ABRIR UN DOCUMENTO **********************/
   	    open_file: function(id) {
   	    	var self = this; 
   	        var action_manager = new openerp.web.ActionManager(this);
   	        var dialog = new openerp.web.Dialog(this, {
   	        	title: _t('Relation Documents'),
   	            width: 800,
   	            heigth: 400,
   	            buttons : [
   	                       {text: _t("Save"), click: function() {
   	   	                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
   	   	                    form_view.do_save(function()  {
   	   	                    	self.wastebasket(id,"document","edit");
                       			tree.removeData();
   	   				    		self.unbind_element();	
   	   				    		self.get_data();
      	                    	}).then(function() {
   	   	                    	 dialog.close();
   	   						});                                     
   	   	                }},
   	   	                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},	               
   	            ]
   	        }).open();
   	        action_manager.appendTo(dialog.$element);
   	        action_manager.do_action({
   	            res_model : 'ir.attachment',
   	            res_id: parseInt(id),
   	            views : [[false, 'form']],
   	            target: "current",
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
   	    
   	    /********************* (FUNCION) CREAR UN DOCUMENTO **********************/
   	    create_document: function(current_dossier) {
   	    	var self = this;
   	        var action_manager = new openerp.web.ActionManager(this);
   	        var dialog = new openerp.web.Dialog(this, {
   	        	title: _t('Relation Documents'),
   	            width: 800,
   	            heigth: 400,
   	            buttons : [
   	                       {text: _t("Save"), click: function() {
   	   	                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
   	   	                    form_view.do_save(function(result) {
   	   	                    	self.wastebasket(result.result,"document","create");
   	   	                    	tree.removeData();
   	   				    		self.unbind_element();	
   	   				    		self.get_data();
   	   	                    }).then(function() {
   	   	                    	 dialog.close();
   	   						});                                     
   	   	                }},
   	   	                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},               
   	            ]
   	        }).open();
   	        var active_ids = new Array();
   	        active_ids[0]=parseInt(current_dossier);
   	        action_manager.appendTo(dialog.$element);
   	        action_manager.do_action({
   	            res_model : 'ir.attachment',
   	            context: {"active_ids": active_ids},
   	            views : [[false, 'form']],
   	            target: "current",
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
   	    
   	    /********************* (FUNCION) ELIMINAR UN DOCUMENTO **********************/
   	    delete_document: function(file) {
   	    	var self = this;
   	    	new openerp.web.Model("ir.attachment").get_func("unlink")(file).pipe(function() {
   	    			id_file = null;
       			 	tree.removeData();
   		    		self.unbind_element();
   		    		self.get_data();
   	    		 });
   	    },
   	    
   	    /********************* (FUNCION) UNBIND ELEMENTO **********************/
   	    unbind_element: function() {
   	    	tree.unbind();
           	$("#create-dossier").unbind();
           	$("#edit-dossier").unbind();
           	$("#delete-dossier").unbind();
           	$("#create-document").unbind();
           	$("#edit-document").unbind();
           	$("#delete-document").unbind();
           	$("#search").unbind();
           	$("#hide_wastebasket").unbind();
   	    },
   	    
   	    tinyscrollbar_update: function(){
   	    	$('#lc-scrollbar').tinyscrollbar_update();
   	    },
   	    
   	    clear_wastebasket: function(){
   	    	$(".overview").empty();
   	    },
   	    
   	    hide_wastebasket: function(){
   	    	$("#lc-scrollbar").hide();
       		$("#clear_wastebasket").hide();
   	    	flag_hide = true;
   	    },
   	    
   	    show_wastebasket: function(){
   	    	$("#lc-scrollbar").show();
       		$("#clear_wastebasket").show();
   	    	flag_hide = false;
   	    },
   	    
   	    wastebasket: function(id, type, fun) {
   	    	var fecha = new Date()
   	    	if(type == "document"){
       			var o = new openerp.web.Model("document.directory").get_func("get_name_by_id_doc")(parseInt(id)).pipe(function(result) {
   	    			if(fun == "delete"){
   		    			$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Deleted document: ")+"\""+result+"\""+" by user: "+user_name+"."+"</div></li>");
   		    		}
   		    		else if(fun == "edit"){
   		    			$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Edited document: ")+"\""+result+"\""+" by user: "+user_name+"."+"</div></li>");
   		    		}
   		    		else if(fun == "create"){
   		    			$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Created document: ")+"\""+result+"\""+" by user: "+user_name+"."+"</div></li>");
   		    		}
   	            });	
   	    	}
   	    	else if(type == "dossier"){
   	    		var o = new openerp.web.Model("document.directory").get_func("get_name_by_id_dossier")(parseInt(id)).pipe(function(result) {
   		    		if(fun == "delete"){
   		    			$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Deleted dossier: ")+"\""+result+"\""+" by user: "+user_name+"."+"</div></li>");
   		    		}
   		    		else if(fun == "edit"){
   		    			$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Edited dossier: ")+"\""+result+"\""+" by user: "+user_name+"."+"</div></li>");
   		    		}
   		    		else if(fun == "create"){
   		    			$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Created dossier: ")+"\""+result+"\""+" by user: "+user_name+"."+"</div></li>");
   		    		}
   	    		});	
   	    	}
   	    	else if(type == "search"){
   	    		$(".overview").append("<li><div id=\"waste\">"+fecha+_t(": Search made ​​with: ")+"\""+id+"\""+" by user: "+user_name+"."+"</div></li>");
   	    	}
   	    },
   	});
   
};