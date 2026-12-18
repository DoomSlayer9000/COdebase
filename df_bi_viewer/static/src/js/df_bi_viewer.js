
openerp.df_bi_viewer = function (openerp) {

	var _t = openerp.web._t,
        _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;
    
    var self = this;
    
    openerp.web.client_actions.add('df.bi.viewer.ui', 'openerp.df_bi_viewer.Widget');
    
    var Widget =  openerp.web.Class.extend({
    	
    	init:function(id,name, category, type, state, rows, columns, measures,filters,cube,schema){    		
    		//states new, saved, changed
    		this.id = id ? this.id = id : null;
    		this.state = 'new';
    		this.name = name ? this.name = name : _t('untitled');
    		this.type = type ? this.type = type : "table";    		
    		this.rows = rows ? this.rows = rows : [];
    		this.columns = columns ? this.columns = columns : [];
    		this.measures = measures ? this.measures = measures : [];
    		this.filters = filters ? this.filters = filters : [];
    		this.cube = cube ? this.cube = cube : '';
    		this.schema = schema ? this.schema = schema : '';
    	},
    	has_content : function (action){

    		if((this.rows.length != 0 || this.columns.length != 0)){
    			
    			if(action){
    				
    				return 1;
    				
    			}
    			else if (this.state != 'saved'){
    				
    				return 1;
    				
    			}
    			else{
    				
    				return 0;
    			}

    			
    		}
    		return 0;
    		
    	},
    	
    	change_state:function(){
    		if(this.state == 'saved')
			   this.state = 'changed';
    	},
 	  	
    	save: function(){   
    		var self = this;
    		attr = {}
    		attr['id'] = this.id;
        	attr['type'] = this.type;
        	attr['cube'] = this.cube;
        	attr['schema'] = this.schema;
        	attr['rows'] = this.rows;
        	attr['columns'] = this.columns;        	
        	attr['measures'] = this.measures;
        	attr['filters'] = this.filters;
        	this.state = 'saved'; 
        	return $.when(new openerp.web.Model('df.bi.widget').get_func("save")(attr));
    	},
    	
    	load_from_attr : function(attr){
    		
    		this.id = attr['id']; 
    		this.name = attr['name'];
    		this.type = attr['type'];  
    		this.cube = attr['cube'];
    		this.schema = attr['schema'];
    		this.rows = attr['rows'];
    		this.columns = attr['columns'];
    		this.measures = attr['measures'];
    		this.filters = attr['filters'];
    		this.state = 'saved';
    	}
    });
    
    openerp.df_bi_viewer.Widget = openerp.web.View.extend({
    	
        template: 'template_viewer',
        
        init: function(parent) {
        	
        	this._super(parent);
        	this.store = new Store();
        	this.viewer = new openerp.df_bi_commons.Widget();
        	this.filters_in_use = 0;
        	this.widget = new Widget();
        	
        	
        	
		},
		start: function() {
		    
			this.viewer.appendTo($("#bottom-content"));
			this.fetch_schemas();
			this.make_droppable();
			this.swap_to_table();
			this.init_template();
			//openerp.webclient.set_title(_t('Olap Viewer'));
			this.check_to_open_widget();
			
			
		},
		check_to_open_widget: function (){
			
			var self = this;
			$.when(new openerp.web.Model("df.bi.widget").get_func("open_saved")()).pipe(function(result) {
	     		
	     		if(result){
	     			
	     			self.open_widget(result);
	     			
	     		}
	     		
	             
	         });
			
		},

		event_manager : function (sender){
          switch($(sender).attr('id')){
          	
              case 'open_widget_button' : if(!this.widget.has_content())
                  this._search_create_popup("search"); else this.question_dialog('open'); break;
              case 'edit_widget_button': if($(sender).hasClass('button_enabled'))
                  this.save_as_widget();break;
              case 'save-icon': if($(sender).hasClass('button_enabled'))
              	  this.save_widget();break;
			  case 'switch_bar_chart' : this.widget.type = "bar";this.request();break;
			  case 'switch_line_chart' : this.widget.type = "line";this.request();break;
			  case 'switch_pie_chart' : this.widget.type = "pie";this.request();break;
			  case 'switch_table_mode' : this.widget.type = "table";this.request();break;
              default: $(sender).unbind('click');
            }
        },

        /***************** Enable/Disable Buttons ******************/        
        disable_enable:function(sender, enabled, hover_text){
        	var self = this;
        	if(enabled == 1)sender.removeClass('button_disabled').addClass('button_enabled'); 
        	else sender.removeClass('button_enabled').addClass('button_disabled');
        	sender.attr('title', hover_text);
        	sender.unbind('click');
        	if(enabled)sender.click(function(){self.event_manager(this);});
        },
        
        disabled_enabled_buttons:function(){ 
        	//self.disable_enable($('#redo_dashboard_button'), this.memento.has_redo(), 'redo (ctrol+z)');
        	//self.disable_enable($('#undo_dashboard_button'), this.memento.has_undo(), 'undo (ctrol+y)');
        	 
        	//Always Enabled
    		//self.disable_enable($('#help'), true, _lt('Help'));
    		//self.disable_enable($('#new_dashboard_button'), true, _lt('New'));
        	var enabled_button = this.widget.has_content();
        	//enabled_button ? $('#dashboard-information').show('slow') : $('#dashboard-information').hide();
    		//Save    		
    		sender = $('#save-icon');
    		if(enabled_button == 1){
    			
    			hover_text = _t('Save');
    		}
    		else{
    			
    			hover_text = _t('No widget to save');
    		}
    		this.disable_enable(sender, enabled_button, hover_text);
    		//Edit    		
        	sender = $('#edit_widget_button');
        	enabled_button = this.widget.state == 'saved';
        	hover_text = enabled_button ? hover_text = _lt('Edit') : _lt('Requiered to save widget before edit');
    		this.disable_enable(sender, enabled_button, hover_text);
    		
    		
    		//Table
    		enabled_button = false;
    		hover_text_tmp = _t("Widget is rendered in table mode already");
    		if(this.widget.type != "table"){
    			
    			enabled_button = true;
    			
    		}
    		if(!this.widget.has_content(true)){
    			
    			hover_text_tmp = _t("Make a widget first");
    			
    		}
    		sender = $('#switch_table_mode');
    		hover_text = enabled_button ? hover_text = _lt('Switch to table mode') : hover_text_tmp;
    		this.disable_enable(sender, enabled_button, hover_text);
    		
    		//Bar chart
    		enabled_button = false;
    		hover_text_tmp = _t("Widget is rendered in bar graph mode already");
    		if(this.widget.has_content(true) && this.widget.type != "bar"){
    			
    			enabled_button = true;
    			
    		}
    		if(!this.widget.has_content(true)){
    			
    			hover_text_tmp = _t("Make a widget first");
    			
    		}
    		sender = $('#switch_bar_chart');
    		hover_text = enabled_button ? hover_text = _lt('Switch to bar graph mode') : hover_text_tmp;
    		this.disable_enable(sender, enabled_button, hover_text);
    		
    		//Line chart
    		enabled_button = false;
    		hover_text_tmp = _t("Widget is rendered in line graph mode already");
    		if(this.widget.has_content(true) && this.widget.type != "line"){
    			
    			enabled_button = true;
    			
    		}
    		if(!this.widget.has_content(true)){
    			
    			hover_text_tmp = _t("Make a widget first");
    			
    		}
    		sender = $('#switch_line_chart');
    		hover_text = enabled_button ? hover_text = _lt('Switch to line graph mode') : hover_text_tmp;
    		this.disable_enable(sender, enabled_button, hover_text);
    		
    		
    		//Pie chart
    		enabled_button = false;
    		hover_text_tmp = _t("Widget is rendered in pie graph mode already");
    		if(this.widget.has_content(true) && this.widget.type != "pie"){
    			
    			enabled_button = true;
    			
    		}
    		if(!this.widget.has_content(true)){
    			
    			hover_text_tmp = _t("Make a widget first");
    			
    		}
    		sender = $('#switch_pie_chart');
    		hover_text = enabled_button ? hover_text = _lt('Switch to pie graph mode') : hover_text_tmp;
    		this.disable_enable(sender, enabled_button, hover_text);
    		this.load_state();
    		//open
    		/*$.when(new openerp.web.Model(self.model).get_func("exist_dashboard")().pipe(function(result){ 
    			enabled_button = result;
    			sender = $('#open_widget_button');
    			hover_text = enabled_button ? hover_text = _lt('Open') : _lt('No widget to open');
	    		self.disable_enable(sender, enabled_button, hover_text);
    		}));*/
    		var self = this;
    		return new openerp.web.Model('df.bi.widget').get_func("has_widgets_to_open")().pipe(function(result){
					
				sender = $('#open_widget_button');
				hover_text = result ? hover_text = _lt('Open') : _lt('No widgets to open');
	    		self.disable_enable(sender, result, hover_text);
				
			});
        },
        
        save_widget: function(action){
        	
        	
            if(this.widget.id != null){
                
                this.widget.save();
                this.disabled_enabled_buttons();
                this.do_event(action);
           	}
           	else{
           		
           		this.save_as_widget(action);
           	}
           	
        },
        save_as_widget : function (action) {
          
          		var self = this;
          		var action_manager = new openerp.web.ActionManager(this);
		        var dialog = new openerp.web.Dialog(this, {
		        	title: _t('Save widget'),
		            width: 800,
		            buttons : [
		                {text: _t("Cancel"), click: function() { 
		                	self.do_event(action);
		                	dialog.close(); 
		                }},
		                {text: _t("Save"), click: function() {
		                    
		                    
		                    var form_view = action_manager.inner_viewmanager.views.form.controller;
		                    self.widget.name = form_view.get_fields_values().name
		                    self.widget.category = form_view.get_fields_values().category
		                    self.widget.description = form_view.get_fields_values().description                
	                    	form_view.do_save(function() {
	                    		
	                    		self.widget.id = form_view.get_selected_ids()[0];
	                    		self.widget.save();
	                    		self.disabled_enabled_buttons();
	                    		self.do_event(action);
	                    		self.request(true);
	                    		dialog.close();
	                    		
	                    	});
	                    	
		                    
		                                        
		                }}
		            ]
		        }).open();
		        action_manager.appendTo(dialog.$element);
		        action_manager.do_action({
		            res_model : 'df.bi.widget',
		            res_id: this.widget.id,
		            views : [[false, 'form']],
		            type : 'ir.actions.act_window',
		            flags : {
		                search_view: false,
		                sidebar : false,
		                views_switcher : false,
		                action_buttons : false,
		                pager: false,
		                display_title : false,
		                designer : true
		            }
		            
		        });
          
        },
        load_state: function(){
            $('#widget-information ul li.oe-arrow-list-selected').removeClass('oe-arrow-list-selected');
            switch(this.widget.state){
            	
                case 'new' : $('#new').addClass('oe-arrow-list-selected');break;
                case 'saved': $('#saved').addClass('oe-arrow-list-selected');break;
                case 'changed' : $('#unsaved').addClass('oe-arrow-list-selected');break;
            }
        },
        _search_create_popup: function(view, ids, context) {
        	
			var self = this;
			var resultmode = true;
			var modelrelated = 'df.bi.widget';
			self.rpc({
			url: '/web/dataset/call',
			async: false
			}, {
				model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
			}).then(function (result) {
			resultmode = result
			});
			var pop = new openerp.web.form.SelectCreatePopup(this);
			pop.select_element(
			modelrelated,
			{
			title:  _t("Open: ") + _t('Widget'),
			initial_ids:  ids,
			initial_view: view,
			disable_multiple_selection: true,
			list_view_options:{
			        // records can be selected one by one
			        'selectable': false,
			        // list rows can be deleted
			        'deletable': true,
			        // whether the column headers should be displayed
			        'header': true,
			        // display addition button, with that label
			        'addable': null,
			        // whether the list view can be sorted, note that once a view has been
			        // sorted it can not be reordered anymore
			        'sortable': false,
			        // whether the view rows can be reordered (via vertical drag & drop)
			        'reorderable': false,
			        // display an edit icon linking to form view
			        'isClarkGable': false,
			        
			        'limit' : 10
			    }
			},
			[],
			//self.build_domain(),
			//new openerp.web.CompoundContext(self.build_context(), context || {})
			{}
			);
			pop.on_select_elements.add(function(element_ids) {
				
				if(String(element_ids[0]) != self.widget.id ){
					
					self.open_widget(element_ids[0]);
					
				}
			});
			pop.dataset.on_unlink.add(function(element_ids) {
				
				if(element_ids[0]==self.widget.id){
					self.new_widget(true);
				};
				return new openerp.web.Model(modelrelated).get_func("delete_widget")(element_ids[0]).pipe(function(){
					
					self.disabled_enabled_buttons();
					
				});
			});
		} ,
		
		open_widget : function (id){
			
			var self = this;
			return new openerp.web.Model("df.bi.widget").get_func("get_by_id")(id).pipe(function(result) {
               
                var attr = {'id':id,'name':result['name'],'type':result['type'],'cube':result['cube']['id'],'schema':result['schema']['id']};
                attr['rows'] = result['rows'];
                attr['columns'] = result['columns'];
                attr['measures'] = result['measures'];
                attr['filters'] = result['filters'];
                self.widget.load_from_attr(attr);
                self.load_tree(result);
				
            });
			
		},
		load_tree : function (widget){
			
			$("#schemas-select>option[value='"+widget['schema']['name']+"']").attr('selected','true');
			$deferred = this.full_cube_select_fetch(true);
			$deferred.done(function(){
				
				$("#cubes-select>option[value='"+widget['cube']['name']+"']").attr('selected','true');
				
			});
			
		},
		
		build_visual_widget : function(){
			
			
			var rows = this.widget.rows;
			var filter_id = false;
			var filter_count = 0;
			for(var i=0,j=rows.length; i<j; i++){
			  
			  	filter_id = false;
			   	var source = $("[numerical_id='"+rows[i]['numerical_id']+"']");
			   	var target = $('#droppable_rows');
			   	if(rows[i]['filter_id'] != ''){
			   		
			   		filter_id = rows[i]['filter_id'];
			   		filter_count++;
			   		
			   	}
			   	var id = this.create_div(source,target,false,filter_id);
			   	if(rows[i]['filter_id'] != ''){
			   		
			   		this.add_or_refresh_tool_tip(filter_id,id);
			   		
			   	}
			  
			};
			var columns = this.widget.columns;
			for(var i=0,j=columns.length; i<j; i++){
			  	
			  	filter_id = false;
			   	var source = $("[numerical_id='"+columns[i]['numerical_id']+"']");
			   	var target = $('#droppable_columns');
			   	if(columns[i]['filter_id'] != ''){
			   		
			   		filter_id = columns[i]['filter_id'];
			   		filter_count++;
			   		
			   	}
			   	var id = this.create_div(source,target,false,filter_id);
			   	if(columns[i]['filter_id'] != ''){
			   		
			   		this.add_or_refresh_tool_tip(filter_id,id);
			   		
			   	}
			  
			};
			filter_id = false;
			var measures = this.widget.measures;
			for(var i=0,j=measures.length; i<j; i++){
			  
			   	var source = $("[numerical_id='"+measures[i]['numerical_id']+"']");
			   	var target = $('#droppable_measures');
			   	this.create_div(source,target,false,filter_id);
			  
			};
			$('#filters_in_use').html(filter_count);
			this.filters_in_use = parseInt(filter_count,10);
			this.request(true);
			
			
		},
		do_event: function(action){
            switch(action){
            	
                case 'open' : this._search_create_popup("search"); break;
                case 'new' : this.new_widget(); break;
                case 'change' : this.new_widget();break;
            }
        },
		
		question_dialog: function(action){
            
            var self = this;
			title = _lt('Save widget');
            var text_tr = _lt('Note:</b> The changes wil be lost.</p>');
            var img =  '<img id="question" src="/df_bi_viewer/static/src/img/confirm.png"/>';
            var text = '<div id="text"><p>' + title + ' <b id="dashboard_name">"' + this.widget.name +
            '"</b></p>' + '<p><b id="note">' + text_tr +'</div>';
            var body = '<div class="dialog_question">' + img + text + '</div>';
            
			var dialog = new openerp.web.Dialog(this,{
		 		width: '35%',
		     	title: title,
		     	buttons : [
		     		{text: _t("Yes"), click: function() {
		     				
		     				dialog.close();
		     			 	self.save_widget(action); 
		     			 	
		     			 
		     			 }
		     		},
	                
	                {text: _t("No"), click: function() {
	                	
	                	dialog.close();
	                	self.do_event(action);
	                	
                        
	                }},
	                {text: _t("Cancel"), click: function() { dialog.close(); }},
	            ]	                
		     }).open();
		     dialog.$element.append(body);
		},
		
		fetch: function(osvModel, fields, domain,my_key) {
			    
			 
			 	var self = this;
	            var dataSetSearch;
	            dataSetSearch = new openerp.web.DataSetSearch(this, osvModel, {}, domain);
	            return dataSetSearch.read_slice(fields, 0).then(function(result) {
	            	
	                return self.store.set(osvModel, result,my_key);
	            });
	    },
		
		fetch_schemas : function() {
			
			//$.when(this.fetch('df.bi.schema', ['name'])).pipe(_.bind(this.full_schema_select, this));
			$.when(this.fetch('df.bi.schema', ['name'],[['cube_ids','!=','False']])).pipe(_.bind(this.full_schema_select, this));
			
		},
        
		full_schema_select: function() {
			
			var schemas = this.store.get('df.bi.schema');
			for (x = 0; x < schemas.length; x ++)
			{
				var list = '<option value="'+schemas[x].name+'">'+schemas[x].name+'</option>';
				$('#schemas-select').append(list);
			}
			var self = this;
			$("#schemas-select").change(function(){ self.full_cube_select_fetch();});
			
		},
		
		full_cube_select_fetch : function(to_open) {
			
			if(!to_open){
				
				if(this.widget.has_content()){
					
					this.question_dialog('change');
					
				}
				else{
					
					if($("#schemas-select").attr('value')=='None'){
						this.new_widget(true);
					}
				}
				var selected = $("#schemas-select").attr('value');
				if(selected != "None"){
					
					return $.when(this.fetch('df.bi.cube', ['name','schema_id','dimension_ids','measure_ids'],[['schema_id.name','=',selected]])).pipe(_.bind(this.full_cube_select, this));
				}
			}
			else{
				
				var selected = $("#schemas-select").attr('value');
				return $.when(this.fetch('df.bi.cube', ['name','schema_id','dimension_ids','measure_ids'],[['schema_id.name','=',selected]])).pipe(_.bind(this.full_cube_select, this));
				
			}
			
		},
		new_widget : function(schema){
			
			if(schema){
				$("#schemas-select>option[value='None']").attr('selected','true');
				this.widget = new Widget();
				this.load_state();
				this.disabled_enabled_buttons();
				$('#cubes-select').html('');
				var list = '<option value="None">'+_t('None')+'</option>';
				$('#cubes-select').append(list);
				$('#left-content').html('');
				$('#lc-up, #lc-down').hide();
				this.clean_droppable_area();
			}
			else{
				this.widget = new Widget();
				this.load_state();
				this.disabled_enabled_buttons();
				this.clean_droppable_area();
			}
			
		},
		clean_droppable_area : function() {
			
			rows_div = $('#droppable_rows').empty();
			columns_div = $('#droppable_columns').empty();
			filters_div = $('#droppable_filters').empty();
			measures_div = $('#droppable_measures').empty();
			this.viewer.clear();
			return;
			
			
		},
		
		full_cube_select: function() {
			
			$('#cubes-select').html('');
			var cubes = this.store.get('df.bi.cube');
			for (x = 0; x < cubes.length; x ++)
			{
				var list = '<option value="'+cubes[x].name+'">'+cubes[x].name+'</option>';
				$('#cubes-select').append(list);
			}
			var self = this;
			$("#cubes-select").change(function(){ self.get_tree_structure();});
			this.get_tree_structure();
			
		},
		
		get_tree_structure : function() {
			
			this.clean_droppable_area();
			var selected_schema = $("#schemas-select").attr('value');
			var selected_cube = $("#cubes-select").attr('value');
			var self = this;
			return new openerp.web.Model("df.bi.cube").get_func("get_tree")(selected_schema,selected_cube).pipe(function(result) {
                
				self.build_tree(result);
				
            });
			
		},
		
		hide_show_sliders: function() {
			$('#left-content').css('height', function(){
	    		return $('#droppable-area').outerHeight() + $('#bottom-content').outerHeight() - 23;
	    	});	
			if($('#left-content ul:first-child').outerHeight() > $('#left').outerHeight())
				$('#lc-up, #lc-down').show();
			else
				$('#lc-up, #lc-down').hide();
		},
		create_div : function(source, target,request,filter_id){
			
			source.children().css("color","gray");
        	source.children().css("cursor","default");
        	var numerical_id = String(source.attr('numerical_id'))
        	var div = "<div id='div_"+source.attr("id")+"' numerical_id = '"+numerical_id+"' ";
        	if(filter_id){
        		
        		div += "filter_id='"+String(filter_id)+"' red_class='True' ";
        	}
        	var id = source.attr("id");
        	if(id.substring(0,id.indexOf("_"))=="measure")
    		{
        		div += " class=\"measure\"";
        		$.jstree._reference("#left-content").set_type ("measure_disable",source);
    		}
        	else if (id.substring(0,id.indexOf("_"))=="level")
    		{
        		div += " class=\"dimension\"";
        		$.jstree._reference("#left-content").set_type ("dimension_disable",source);
    		}
    		
        	if (id.substring(0,id.indexOf("_"))=="level")
    		{
        		div += "><div class=\"level_filter\" title=\""+_t("Click here to create filter for this level")+"\"/>";
    		}
    		else{
    			
    			div += ">";
    		}
			div += "<p class=\"droppable-text\">"+source.text()+"</p>";

        	div+= "<div id=" + id + "_close" + ">close</div></div>";
        	$("#"+target.attr("id")).append(div);
        	//data.o.attr("rel","disable")
        	
        	this.remove_element();
        	$('#div_'+source.attr("id")).draggable({
    			helper:'clone',
    		});//(id.substring(0,id.indexOf("_"))=="level")||(id.substring(0,id.indexOf("_"))=="measure")*/
        	this.filter_action();
        	if(request){
        		
        		this.request();
        		
        	}
        	return 'div_'+source.attr("id");
    		
			
		},
		
		build_tree : function(result) {
			
			$('#left-content').html('');
			var data = result;
			$.jstree._themes = "/df_bi_viewer/static/lib/themes/";
			var self = this;
			$("#left-content").jstree({ 
				"core" : {},
				"html_data" : {
					"data" : data
				},
				"plugins" : [ "themes", "html_data","dnd" ,"types","crrm"],
				"themes" : {
				            "theme" : "apple_viewer",
				            "dots" : false,
				            "icons" : true,
				        },
		        "crrm" : {
		            "move" : {
		              "check_move" : function (m) {
		                return false;
		              },
		            },
		          },
		          
		        "dnd" : {
		        			
        		            "drop_finish" : function (data) {
        		               
        		            	if($(data.r)[0] === $(data.e.currentTarget)[0]){
        		            		self.create_div(data.o,data.r,true,false);
        		            	}
        		            	
        		            },
        		            "drop_check" : function (data) {

        		            	//$('.droppable-areas').removeClass('droppable-areas');
        		            	var id_measure = data.o.attr("id");
        		            	var id = data.r.attr("id");
        		            	if( id == "droppable_measures"){        		            		       		            		
        		            		if(id_measure.indexOf('measure')!=-1){
        		            			//$('.droppable-areas').removeClass('droppable-areas');
        		            			//$('#' + id).addClass('droppable-areas');
        		            			return {
        								
		        							after : false, 
		        							before : false, 
		        							inside : true 
	        							}
        		            		}
        		            		return false;
        		            		
        		            		
        		            	}        		            	
        						else if((id == "droppable_rows")||(id == "droppable_columns")||(id == "droppable_filters")) {        							
        							if(id_measure.indexOf('measure')!=-1){
        		            			
        		            			return false;
        		            		}
        		            		//$('.droppable-areas').removeClass('droppable-areas');
        		            		//$('#' + id).addClass('droppable-areas');
        							return {
        								
	        							after : false, 
	        							before : false, 
	        							inside : true 
        							}
        						}
        					    return false;
        					},
        		            "drop_target" : "#droppable_rows,#droppable_columns,#droppable_measures",
        		            
        		        },
		        "types" : {
					"types" : {
						"dimension_disable" : {
							
							//"icon" : {"image" : "http://static.jstree.com/v.1.0rc/_docs/_drive.png" },
							"select_node" : false,
							"start_drag" : false,
							"icon" : {"image" : "/df_bi_viewer/static/src/img/dims_disabled.png" },
							"valid_children" : [],
							
						},
						"measure_disable" : {
							
							//"icon" : {"image" : "http://static.jstree.com/v.1.0rc/_docs/_drive.png" },
							"select_node" : false,
							"start_drag" : false,
							"icon" : {"image" : "/df_bi_viewer/static/src/img/measures_disabled.png" },
							"valid_children" : [],
							
						},
						"dimmension" : {
							
							"select_node" : false,
							"start_drag" : false,
		                    //"move_node" : false,
							"valid_children" : ["nothing"],
							
						},
						"hierarchy" : {
							
							"select_node" : false,
							"start_drag" : false,
		                    //"move_node" : false,
							"valid_children" : [],
							
						},
						"level" : {
							
							"icon" : {"image" : "/df_bi_viewer/static/src/img/dims.png" },
							"select_node" : false,
							"valid_children" : [],
		                    //"move_node" : false,
							
						},
						"measure_container" : {
							
							//"icon" : {"image" : "/df_bi_viewer/static/lib/themes/apple/hand-blue.png" },
							"select_node" : false,
							"valid_children" : [],
							"start_drag" : false,
							//"start_drag" : false,
		                    //"move_node" : false,
							
						},
						"measure" : {
							
							"icon" : {"image" : "/df_bi_viewer/static/src/img/measures.png" },
							"select_node" : false,
							"valid_children" : [],
							//"start_drag" : false,
		                    //"move_node" : false,
							
						},
					}
				},
			});
			var tree = $("#left-content");
		    tree.bind("loaded.jstree", function (event, data) {
		        tree.jstree("open_all");
		        self.hide_show_sliders();
		        if(self.widget.state == 'saved'){
		        	
		        	self.build_visual_widget();
		        }
		         
		    });
		    
		},
		filter_action : function(){
			
			$('.level_filter').unbind('click');
			var self = this;
			$('.level_filter').bind('click', function(e) {
				
				if(e.target == this){
					
					var $target = $(e.target);
					var node_id = $target.parent().attr("id");
					var num_id = $target.parent().attr("numerical_id");
					var temp = String(num_id).split('_');
					var level =  temp[temp.length -1];
					var hierarchy = temp[temp.length -2];
					var dimension = temp[temp.length -3];
					self.get_name_level(level,hierarchy,dimension,node_id);
					e.stopPropagation();
				}
				
				
				
			});
			
		},
		//Function to activate remove action of X in new div
		remove_element : function() {
			
			$(".dimension > div[id$='_close']").unbind('click');
			$(".measure > div[id$='_close']").unbind('click');
			var self = this;
			$(".dimension > div[id$='_close']").click(function(e) {
				var $target = $(e.target);
				var node_id = $target.parent().attr("id");
				node_id = node_id.substring(node_id.indexOf("_")+1);
				var $node = $("#"+node_id);
				$.jstree._reference("#left-content").set_type ("level",$node);
				$node.children().css("color","black");
				$node.children().css("cursor","pointer");
				$target.parent().remove();
				self.request();
				
				
				
			});
			$(".measure > div[id$='_close']").click(function(e) {
				
				var $target = $(e.target);
				var node_id = $target.parent().attr("id");
				node_id = node_id.substring(node_id.indexOf("_")+1);
				var $node = $("#"+node_id);
				$.jstree._reference("#left-content").set_type ("measure",$node);
				$node.children().css("color","black");
				$node.children().css("cursor","pointer");
				$target.parent().remove();
				self.request();
				
				
				
			});
			
		},
		swap_to_graph : function() {
			
			
			
		},
		swap_to_table : function() {
			
			
			
		},
		request : function  (reload) {
			
			var self = this;
			this.widget.rows = [];
			this.widget.columns = [];
			this.widget.filters = [];
			this.widget.measures = [];
			rows_div = $('#droppable_rows > div');
			columns_div = $('#droppable_columns > div');
			measures_div = $('#droppable_measures > div');
			if(columns_div.length == 0 && rows_div.length == 0){
				
				for(var i=0,j=measures_div.length; i<j; i++){
				  
				  	var $target = $(measures_div[i]);
					var node_id = $target.attr("id");
					
					node_id = node_id.substring(node_id.indexOf("_")+1);
					var $node = $("#"+node_id);
					$.jstree._reference("#left-content").set_type ("measure",$node);
					$node.children().css("color","black");
					$node.children().css("cursor","pointer");
					$target.remove();
				  
				};
				this.viewer.clear();
				this.disabled_enabled_buttons()
				$('#viewer-help').show();
				return;
				
			}
			var filter_count = 0;
			for(var i=0,j=rows_div.length; i<j; i++){
			  
			  if($(rows_div[i]).attr("red_class")== "True"){
			  	
				var temp = $(rows_div[i]).attr("filter_id");
				this.widget.filters[filter_count] = temp;
				filter_count ++;
			  }
			  var temp = String($(rows_div[i]).attr('id')).split('_');
			  if(temp == "undefined"){
			  	
			  	continue;
			  	
			  }
			  var string = temp[temp.length -3] + "."+ temp[temp.length -2] + "." + temp[temp.length -1]
			  var numeric_id = String($(rows_div[i]).attr('numerical_id'))
			  this.widget.schema = numeric_id.split('_')[0];
			  this.widget.cube = numeric_id.split('_')[1];
			  this.widget.rows[i] = {'id':string,'numerical_id':numeric_id};
			}
			for(var i=0,j=columns_div.length; i<j; i++){
				
			  if($(columns_div[i]).attr("red_class")== "True"){
			  	
					var temp = $(columns_div[i]).attr("filter_id");
					this.widget.filters[filter_count] = temp;
					filter_count ++;
			  }
			
			  var temp = String($(columns_div[i]).attr('id')).split('_');
			  if(temp == "undefined"){
			  	
			  	continue;
			  	
			  }
			  var string = temp[temp.length -3] + "."+ temp[temp.length -2] + "." + temp[temp.length -1]
			  var numeric_id = String($(columns_div[i]).attr('numerical_id'))
			  this.widget.schema = numeric_id.split('_')[0];
			  this.widget.cube = numeric_id.split('_')[1];
			  this.widget.columns[i] = {'id':string,'numerical_id':numeric_id};
			};
			/*for(var i=0,j=filters_div.length; i<j; i++){
				
			  var temp = String($(filters_div[i]).attr('id')).split('_');
			  var string = temp[temp.length -1]
			  filters[i] = string;
			  
			};*/
			for(var i=0,j=measures_div.length; i<j; i++){
			
			  var temp = String($(measures_div[i]).attr('id')).split('_');
			  var string = temp[temp.length -1]
			  var numeric_id = String($(measures_div[i]).attr('numerical_id'))
			  this.widget.measures[i] = {'id':string,'numerical_id':numeric_id};
			  
			  
			};
			var cube_name = $("#cubes-select").attr('value');
			var schema_name = $("#schemas-select").attr('value');
			if(this.widget.type == "table"){
				
				var deferred = this.viewer.render_in_table_mode(this.widget.rows,this.widget.columns,this.widget.filters,this.widget.measures,cube_name,schema_name,this.widget.id);
				
			}
			else if(this.widget.columns.length != 0 || this.widget.measures.length != 0){
				
				var deferred = this.viewer.render_in_graph_mode(this.widget.rows,this.widget.columns,this.widget.filters,this.widget.measures,cube_name,schema_name,this.widget.id,this.widget.type,this.widget.name);
			}
			else{
				
				$("#dialog-graph").dialog({
					resizable: false,
					height:155,
					width:270,
					modal: true,
					buttons: [
						{text : _t("Acept"), click: function() {
							$(this).dialog('close');
						}}
					]
				});
				return;
			}
			
			deferred.done(function () {
				
				if(!reload){
					self.widget.change_state();
				}
				self.disabled_enabled_buttons();
				
			});
		  
		},
		
		make_droppable : function() {
			
			var self = this;
			$('#droppable-area > ul > li > div').droppable({
				
				drop: function(ev, ui) {

					if($(ui.draggable).parent().attr('id') != $(this).attr('id')){

				        var $clone = $(ui.draggable).clone();
				        $(ui.draggable).remove();
				        $(this).append($clone);
				        $clone.draggable({
		        			helper:'clone',
		        		});
				        self.remove_element();
				        self.request();
			        }
			        
			        									        
				},							
				tolerance: 'intersect',			
			});
			
		},
		
		
	     
	     get_name_level: function(level,hierarchy,dimension,node_id) {
	    	 
	     	var self = this;
	     	var f_id = parseInt($('#'+node_id).attr('filter_id'),10);
	     	var cube_name = $("#cubes-select").attr('value');
			var schema_name = $("#schemas-select").attr('value');
	     	$.when(new openerp.web.Model("df.bi.level.filter").get_func("set_level")({},level,hierarchy,dimension)).pipe(function(result) {
	     		
	     		$.when(new openerp.web.Model("df.bi.level.filter").get_func("get_table")(f_id,schema_name,cube_name)).pipe(function(result) {
		         	        	
		         	self.call_filter_view(node_id,result[0],result[1]);   
		         	
		       });
	     		
	             
	         });
	 	},
	     
	     call_filter_view : function (node_id,table,ids) {
	     	
	     	var self = this;
	     	var aSelected = ids;
	     	var f_id = parseInt($('#'+node_id).attr('filter_id'),10);
	     	var action_manager = new openerp.web.ActionManager(this);
	     	$('#filter_area_top').html('');
	     	action_manager.appendTo($('#filter_area_top'));
	        action_manager.do_action({
	        	
	            res_model : 'df.bi.level.filter',
	            res_id: f_id,
	            views : [[false, 'form']],
	            type : 'ir.actions.act_window',
	            flags : {
	                search_view: false,
	                sidebar : false,
	                views_switcher : false,
	                action_buttons : false,
	                pager: false,
	                display_title : false,
	            }
	            
	        });
	        var dialog = new openerp.web.Dialog(this, {
	        	
	        	title : _t('Create filter'),
	            width: 800,
	            buttons : [
	                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
	                {text: _t("Save"), click: function() {
	                    
	                    
	                    var form_view = action_manager.inner_viewmanager.views.form.controller;                    
                    	form_view.do_save(function() {
                    		
                    		$.when(new openerp.web.Model("df.bi.level.filter").get_func("set_members")(form_view.get_selected_ids()[0],aSelected,form_view.get_fields_values().action)).pipe(function() {
                    			
                    			if(isNaN(f_id)){
                    				
                    				self.add_visual_filter(form_view.get_selected_ids()[0],node_id);
                    				
                    			}
                    			else{
                    				
                    				self.add_or_refresh_tool_tip(form_view.get_selected_ids()[0],node_id);
                    				self.request();
                    			}
                    			
            		         	
            		       });
                    		
                    	}).then(function (){
                    		
                    		dialog.close();
                    		
                    	});
	                    
	                                        
	                }}
	            ]
	        }).open();
	        
	        $('#filter_area').show().appendTo(dialog.$element);
	        $('#filter_area_bottom').html('');
	        $('#filter_area_bottom').append(table);
	        $('#filter_table tr').click(function () {
		        var id = this.id;
		        var name = $(this).children().first().html();
		        var object = {"id":id,"name":name};
		        var index = -1;
		        for(var i=0,j=aSelected.length; i<j; i++){
				  
				  if(aSelected[i].id == id && aSelected[i].name == name){
				  	
				  	index = i;
				  	break;
				  	
				  }
				  
				};
		         
		        if ( index === -1 ) {
		            aSelected.push( object );
		        } else {
		            aSelected.splice( index, 1 );
		        }
		         
		        $(this).toggleClass('row_selected');
		    } );
	        $('#filter_table').dataTable({
	        	
	        	/*"fnRowCallback": function( nRow, aData, iDisplayIndex ) {
		            if ( jQuery.inArray(aData.DT_RowId, aSelected) !== -1 ) {
		                $(nRow).addClass('row_selected');
		            }
		        },*/
		       "sScrollY": "275px",
				//"bPaginate": false,
				"bSort": false,
				"bScrollCollapse": true,
				"sPaginationType": "full_numbers",
				"oLanguage": {
					
		            "sLengthMenu": _t("Display _MENU_ records per page"),
		            "sZeroRecords": _t("Nothing found - sorry"),
		            "sInfo": _t("Showing _START_ to _END_ of _TOTAL_ records"),
		            "sInfoEmpty": _t("Showing 0 to 0 of 0 records"),
		            "sInfoFiltered": _t("(filtered from _MAX_ total records)"),
		            'sSearch': _t("Search"),
		            'oPaginate': {
		            	
				        'sFirst':    _t("First"),
				        'sPrevious': _t("Previous"),
				        'sNext':     _t("Next"),
				        'sLast':     _t("Last"),
				     }
		        }
		        
	        });
	        
		 },
		 
		 add_visual_filter : function (filter_id,node_id) {
		 	
		 	//$('#'+node_id).css({"background-color" : "#FF0000"});
        	$('#'+node_id).attr({"filter_id":filter_id,"red_class":"True"});
        	$('#'+node_id+'>div.level_filter').attr({"title":_t("Click here to edit applied filter")});
        	this.filters_in_use = parseInt(this.filters_in_use,10) + 1;
        	$('#filters_in_use').html(this.filters_in_use);
        	this.add_or_refresh_tool_tip(filter_id,node_id);
        	this.request();	
		 	
        	
		   
		 },
		 add_or_refresh_tool_tip : function (filter_id , node_id) {
		 	
		 	var self = this;
		 	$.when(new openerp.web.Model("df.bi.level.filter").get_func("get_members")(filter_id)).pipe(function(result) {
                
                
	        	$('#'+node_id).qtip({
	        		
					id: node_id,
					/*content: {
						text: 'You must have known to click me from the browser tooltip...!?'
					},*/
					show: {
						event: 'mouseover'
					},
					/*hide: {
						event: 'unfocus'
					}*/
					content: {
						text: $(result[0]),
						title: {
							text: _t(result[1].toString())
						}
					},
					hide: {
						fixed: true,
						delay: 300
					},
					style: {
						classes: 'ui-tooltip-tipped ui-tooltip-rounded ui-tooltip-shadow' //ui-tooltip-light ui-tooltip-rounded ui-tooltip-shadow 
					},
					events: {
						render: function(event, api) {
							
							$('#tip_remove_botton_'+filter_id).unbind('click');
							$('#tip_remove_botton_'+filter_id).click(function(){
								
								$.when(new openerp.web.Model("df.bi.level.filter").get_func("remove_filter")(filter_id)).pipe(function(result) {
                    			    
                    			    if(result){
                    			    	
                    			    	$('#'+node_id).attr("red_class","False")
										$('#'+node_id).css({"background-color" : "#3366CC"});
										$('#'+node_id).attr('filter_id','');
										self.filters_in_use = parseInt(self.filters_in_use,10) - 1;
										$('#filters_in_use').html(self.filters_in_use);
										api.destroy();
										self.request();	
                    			    }
	            		       });
								
								
							});
						}
					}
				});
				
	        });
		   
		 },
		  
	     init_tool_bar : function () {
	     	
	     	var self = this;
			$("#clear-cache-icon").click(function() {
				
				return new openerp.web.Model("df.bi.schema").get_func("clean_cache")().pipe(function(result) {
		        	
		        	if(result){
		        		
		        		$("#dialog-confirm-cache").dialog({
								resizable: false,
								height:155,
								width:250,
								modal: true,
								buttons: [
									{text : _t("Acept"), click: function() {
										$(this).dialog('close');
										self.request();
									}}
								]
							});	
		        	}
		    		
		            
		        });
				
				
			});
		   
		 },
	     
	     init_template : function() {
	    	 	
	    	 	var self = this;
	    	 	this.init_tool_bar();
	    	 	$(document).ready(function(){ 
	    	    	$('#lc-up, #lc-down').hide();
	    	    	$('#submenu').hide();
	    	    	var parent_height = $('#bottom-content').parent().height();
	    	    	var siblings_height_array = $('#bottom-content').siblings().map(function (){
					   return $(this).outerHeight();
					}).get();
					var siblings_height = 0;
					if(siblings_height_array.length !== null){
						for (var i=0; i < siblings_height_array.length; i++) {
						  siblings_height += siblings_height_array[i];
						};
					}
	    	    	$('#bottom-content').css('height', function(){
	    	    		return(parent_height - siblings_height - 10);
	    	    	});	
	    	    	
					$("div#viewer-help ul#slides").cycle({
						timeout: 3000
					});    	    	    			
	    	    });
	    	    	
	    		 $("#arrow-div").click(function(){
	    		 	if($("#droppable-area").hasClass("hide")){
	    		 		
	    		 			$('#right').css('width','80%');
	    		 			$('#left').show();
	    		 			//$("#droppable-area").fadeIn("fast");
	    		 			$("#droppable-area").show();
	    		 			$("#droppable-area").removeClass("hide");
	    		 			$("#arrow-div").addClass("open");
	    		 			if(self.viewer.otable != null){
	    		 				self.viewer.redraw(self.widget.columns.length,self.widget.length,self.widget.id);
	    		 			}
	    		 			
	    		 		}
	    		 	else{
	    		 			$('#left').hide();
	    		 			$('#right').css('width','100%');
	    			 		//$("#droppable-area").fadeOut("fast");
	    			 		$("#droppable-area").hide();
	    			 		$("#droppable-area").addClass("hide");
	    			 		$("#arrow-div").removeClass("open");
	    			 		if(self.viewer.otable != null){
	    		 				self.viewer.redraw(self.widget.columns.length,self.widget.length,self.widget.id);
	    		 			}
	    	 			}
	    		 });
	    		 
	    		 $(function() {
	    			 	
	    			    var speed = 25, scroll = 5, scrolling;
	    			    
	    			    $('#lc-up').mousedown(function() {
	    			        // Scroll the element up
	    			        scrolling = window.setInterval(function() {
	    			            $('#left-content').scrollTop( $('#left-content').scrollTop() - scroll );
	    			        }, speed);
	    			    });
	    			    
	    			    $('#lc-down').mousedown(function() {
	    			        // Scroll the element down
	    			        scrolling = window.setInterval(function() {
	    			            $('#left-content').scrollTop( $('#left-content').scrollTop() + scroll );
	    			        }, speed);
	    			    });
	    			    
	    			    $('#lc-up, #lc-down').bind({
	    			        // click: function(e) {
	    			        //     // Prevent the default click action
	    			        //     e.preventDefault();
	    			        // },
	    			        mouseup: function() {
	    			            if (scrolling) {
	    			                window.clearInterval(scrolling);
	    			                scrolling = false;
	    			            }
	    			        }
	    			    });
	    			});
	    		//this.filter.appendTo($('#filter_area'));
	    		$('#filter_area').hide();
	    		$('#dialog-confirm-cache').hide();
	    		$('#dialog-graph').hide();
	    		$('#dialog-graph-pie').hide();
	    		this.disabled_enabled_buttons();
			
		},
	    
		
    });	
    
    var Store = openerp.web.Class.extend({
        
        get: function(key) {
            
            var stored = localStorage['df_bi_viewer_' + key];
            if (stored)
                return JSON.parse(stored);
            else
                return null;
        },
        set: function(key, value,my_key) {
        	
        	if(my_key)
    		{
		    	var stored = localStorage['df_bi_viewer_' + key+'_'+my_key];
		    	if (stored)
				{
		    		localStorage['df_bi_viewer_' + key+'_'+my_key] = '';
				}
		        localStorage['df_bi_viewer_' + key+'_'+my_key] = JSON.stringify(value);
    		}
        	else
    		{
    			
        		var stored = localStorage['df_bi_viewer_' + key];
		    	if (stored)
				{
		    		localStorage['df_bi_viewer_' + key] = '';
				}
		        localStorage['df_bi_viewer_' + key] = JSON.stringify(value);
    		
    		}
        },
        
    });
    
    
};
