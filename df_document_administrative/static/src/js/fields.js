openerp.df_document_administrative = function (openerp) {
	var _t = openerp.web._t,
		_lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;
    
      
    openerp.web.views.add('tree', 'openerp.web.TreeView1');
    openerp.web.TreeView1 = openerp.web.TreeView.extend(/** @lends openerp.web.TreeView# */{  
    	display_name: _lt('Tree'),
        /**
         * Indicates that this view is not searchable, and thus that no search
         * view should be displayed (if there is one active).
         */
        searchable : false,
       
    getdata: function (id, children_ids) {
    	
        var self = this;

        self.dataset.read_ids(children_ids, this.fields_list()).then(function(records) {
            _(records).each(function (record) {
                self.records[record.id] = record;
            });

            var $curr_node = self.$element.find('#treerow_' + id);
            var children_rows = QWeb.render('TreeView.rows', {
                'records': records,
                'children_field': self.children_field,
                'fields_view': self.fields_view.arch.children,
                'fields': self.fields,
                'level': $curr_node.data('level') || 0,
                'render': openerp.web.format_value,
                'color_for': self.color_for
            });
           
            if ($curr_node.length) {
                $curr_node.addClass('oe-open');
                $curr_node.after(children_rows);
            } else {
                self.$element.find('tbody').html(children_rows);
            }
        });
    },
    
    
    });
    
    openerp.web.client_actions.add('action.export', 'openerp.df_document_administrative.Export_data');
 	openerp.df_document_administrative.Export_data = openerp.web.Dialog.extend({
 			    template: 'export_data',
 			    dialog_title: function () { return _t("Export Backup Administrative Documents"); },
 			    init: function(parent) {
 			        this._super(parent);
  			        this.dataset = new openerp.web.DataSetSearch(this, 'df.document.administrative', this.session.user_context, null);
  			        fields_exported = [];	
  			        var self = this;
  			        self.rpc("/web/export/get_fields", {
	  	                model: self.dataset.model,
	  	                import_compat: Boolean(true)
  			        }, function (records) {
  			        	console.log(records[0]);
  			        	for(var i=0; i<records.length; i++){
  			        		records[i] = {name: records[i].value,
  			                    label: records[i].string};
  			        	}
  			        	fields_exported = records;
  			        	console.log(records);
  			        });
 			    },
 			    
 			    start: function() {
 			        var self = this;
 			        this._super.apply(this, arguments);
 			        this.open({
 			            buttons : [
 			                {text: _t("Close"), click: function() { self.close(); }},
 			                {text: _t("Create Backup"), click: function() { self.on_click_export_data(); }}
 			            ],
 			            close: function(event, ui){ self.close();}
 			        });
 			    },
 			    			    
 			    on_click_export_data: function() {
 			        var self = this;
 			        var exported_fields = fields_exported;
 			        this.dataset.ids = [];
 			        var uid = this.dataset.context.uid;
 			        this.dataset.domain = [["create_uid", "=", uid], ["active_version", "=", true]];
 			        $.blockUI();
 			        exported_fields.unshift({name: 'id', label: 'External ID'});
 			        this.session.get_file({
 			            url: '/web/export/csv',
 			            data: {data: JSON.stringify({
 			                model: this.dataset.model,
 			                fields: exported_fields,
 			                ids: this.dataset.ids,
 			                domain:this.dataset.domain,
 			                import_compat: true,
 			            })},
 			           complete: $.unblockUI,
 			           success: 
 			        	  function() {
	                        self.close();
	                    }
 			        });
 			    },
 			    
 			    close: function() {
 			        this._super();
 			    }
	});
 	
 	openerp.web.client_actions.add('action.import', 'openerp.df_document_administrative.Import_data');
 	
 	function jsonp(form, attributes, callback) {
 	    attributes = attributes || {};
 	    var options = {jsonp: _.uniqueId('import_callback_')};
 	    window[options.jsonp] = function () {
 	        delete window[options.jsonp];
 	        callback.apply(null, arguments);
 	    };
 	    if ('data' in attributes) {
 	        _.extend(attributes.data, options);
 	    } else {
 	        _.extend(attributes, {data: options});
 	    }
 	    $(form).ajaxSubmit(attributes);
 	}
 	openerp.df_document_administrative.Import_data = openerp.web.Dialog.extend({
 			    template: 'import_data',
 			    dialog_title: function () { return _t("Import Backup Administrative Documents"); },
 			    init: function(parent) {
 			        this._super(parent);
  			        this.dataset = new openerp.web.DataSetSearch(this, 'df.document.administrative', this.session.user_context, null);
  			        this.model = 'df.document.administrative';
  			     	this.fields = [];
  			     	this.all_fields = [];
  			     	this.context = this.dataset.get_context();
 			    },
 			    
 			    start: function() {
 			        var self = this;
 			        this._super();
 			        this.open({
 			            buttons: [
 			                {text: _t("Close"), click: function() { self.close(); }},
 			                {text: _t("Import File"), click: function() { self.do_import(); }, 'class': 'oe-dialog-import-button'}
 			            ],
 			            close: function(event, ui) {
 			                self.stop();
 			            }
 			        });
 			       this.toggle_import_button(true);
 			       this.$element.find('#csvfile').change(this.on_autodetect_data);
 			    },
 			    
 			   on_autodetect_data: function() {
 			        if(this.$element.find('#csvfile').val()) { 
 			        	var ext = this.$element.find('#csvfile').val().split('.');
			        	if(ext[ext.length-1] != "csv"){
			        		if(!this.$element.find('#msg').val()){	
			        			this.$element.find('#msg').remove();
			        		}
			        		$('<div id="msg" style="color: red;">'+_t("The File selected is not a .CSV File, please select a .SCV File to import.")+'</div>').insertBefore(this.$element.find('#result'));
			        		this.toggle_import_button(false);	
 			        	}
			        	else{
		        			jsonp(this.$element.find('#import_data'), {
	 			            url: '/web/import/detect_data' 			           
	 			       		}, this.on_import_results);
		        		}
 			        }
 			        else{
 			        	return;
 			        }
 			    },
 			    
 			    on_import_results: function(results) {
 			    	console.log(results);
 			        if (results['error']) {
 			        	$('<div id="msg" style="color: red;">'+_t("The File selected is not a .CSV File, please select a .SCV File to import.")+'</div>').insertBefore(this.$element.find('#result'));
 			        	$('<div id="msg" style="color: red;">'+_t("The File selected can't be imported, may be already exits.")+'</div>').insertBefore(this.$element.find('#result'));
 			        	this.toggle_import_button(true);	
 			            return;
 			        }
 			        if (results['records']) {
		        		var self = this;
		        		self.$element.find('#msg').remove();
		        		headers = results.records[0];
		        		this.toggle_import_button(true);
		        		return;
		        	}
 			        if (results['success']) {
 			            if (this.widget_parent.widget_parent.active_view == "list") {
 			                this.widget_parent.reload_content();
 			            }
 			            this.stop();
 			            return;
 			        }
 			    },
 			    
 			  	toggle_import_button: function (newstate) {
 			        this.$element.dialog('widget')
 			                .find('.oe-dialog-import-button')
 			                .button('option', 'disabled', !newstate);
 			    },
 			    
 			    do_import: function(){
 			    	var indices = [], fields = [];
 			    	var index = 0;
 			    	var notvalues = ['create_date','res_model','number','write_uid','res_name','create_uid','state','res_id','write_date'];
 			    	_.each(headers, function(element) {
 			    		var flag = false;
 			    		_.each(notvalues, function(notval){
	 			    			if(notval == element){
	 			    				index++;
	 			    				flag = true;
	 			    			}
 			    			});
 			    		if(!flag){
 			    			indices.push(index++);
 	 			            fields.push(element);	
 			    		}
 			    	});
	
 			    	jsonp(this.$element.find('#import_data'), {
			            url: '/web/import/import_data',
			            data: {
 			    			csvcode: 'utf-8', 
 			    			csvdel: '"', 
 			    			csvsep: ',', 
			                model: this.model,
			                meta: JSON.stringify({
			                    skip: 1,
			                    indices: indices,
			                    fields: fields,
			                    context: this.context
			                })
			            }
			        }, this.on_import_results);
 			    },
 			    
 			    close: function() {
 			        this._super();
 			    }
	});

};
