
openerp.df_base_web_fields = function (openerp) {

    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;

    var date_format_to_mask = openerp.df_base_web.utils.date_format_to_mask;
    var str_to_boolean = openerp.df_base_web.utils.str_to_boolean;
    var VF = openerp.df_base_web.utils.VF;
    var commands = openerp.df_base_web.utils.commands;

    openerp.web.form.Widget.include({
        compute_domain: openerp.web.form.compute_domain,
        process_modifiers: function() {
            for (var a in this.modifiers) {
                this[a] = this.compute_domain(this.modifiers[a], this.view.fields);
            }
        }
    });

    openerp.web.form.Field.include({
    	//-Yordan -Agregando mensaje personalizado para los campos incorrectos
    	init: function () {
            this._super.apply(this, arguments);
            var options = this.get_definition_options();
            if(options.invalidMsg){
            	this.invalidMsg = options.invalidMsg;
            	this.defaultMsg = false;
            }else
            	this.defaultMsg = true;
        },
        //-END
        is_dirty : function() {
            return this.dirty && (!this.readonly || str_to_boolean(this.get_definition_options().rosend));
        },
        update_dom: function(show_invalid) {
            this._super.apply(this, arguments);
            if (!this.disable_utility_classes) {
                this.$element.toggleClass('invalid', !this.is_valid());
            }
        },
        process_modifiers: function() {
            this._super.apply(this, arguments);
            var options = this.get_definition_options();
            if(this.options == undefined){
                this.options = {};
            }
            if(options.modifiers){
                var self = this;
                Object.keys(options.modifiers).forEach(function(key) {

                    if(key == 'color' || key == 'background-color'){
                        Object.keys(options.modifiers[key]).forEach(function(c) {
                            var color = self.compute_domain(options.modifiers[key][c], self.view.fields);
                            if(color){
                                self.options[key] = c;
                            }
                        });
                        self.$element.children().css(key,self.options[key]);
                    } else{
                        self.options[key] = self.compute_domain(options.modifiers[key], self.view.fields);
                    }
                });
            }
        }
    });

    openerp.web.form.FieldChar.include({
        init: function () {
            this._super.apply(this, arguments);
            var options = this.get_definition_options();
            this.options = options;
            if(options.regex){
                this.regex = new RegExp(options.regex);
            }
        },
        //-Yordan- agregado la opcion de configurarle una mascara y las opciones de la mascara
        start: function() {
	        this._super.apply(this, arguments);
	        var input = this.$element.find('input');
	        input.change(this.on_ui_change);
	        if(this.options.mask)
	        	input.mask(this.options.mask,this.options.mask_options);
    	},
    	//-END-
        validate: function() {
            this.invalid = false;
            var value = '';
            if(!this.defaultMsg && this.tmpMsg)
            	this.invalidMsg = this.tmpMsg;
            try {
                value = openerp.web.parse_value(this.$element.find('input').val(), this, '')
                if(value.length > 0){
                    value = _.str.trim(value);
                }
                this.invalid = this.required && value === '';
            } catch(e) {
                this.invalid = true;
            }
            if(!this.invalid && !this.invisible && this.regex && value !== ''){
            	this.invalid = !this.regex.test(value);
                if(this.defaultMsg){
                   	this.invalidMsg = _t("Invalid value.");
                }
            }
            if(!this.invalid && !this.invisible && this.field.size && value.length > this.field.size){
            	this.tmpMsg = this.invalidMsg;
                this.invalidMsg = _t("The size of the field must be lower than")+" "+ this.field.size;
                this.invalid = true;
            }
        },
        //-Noel- Actualizando el método Trim en los campos Char
        get_value: function() {
            var value = this._super();
            if(this.field.type == "char"){
            	if(value){
                	var final_value = _.str.trim(value);
                	if(!final_value){
                		final_value = null;
                	}
                	return final_value;
            	}
            }
            return value;
        }
        //-END-

    });

     openerp.web.form.FieldFloat.include({
     	//-Yordan- agregado mascaras por defecto a los campos numericos
        init: function () {
            this._super.apply(this, arguments);
            if(!this.options.mask){
            	this.options.mask_options={};
            	if(this.field.type == 'integer'){
            		this.options.mask="0999999999";
                }
                else if(this.field.type == 'integer_big'){
					this.options.mask="0999999999999999999";
				}
				else if(this.field.type == 'float'){
					if(this.type == 'float_time'){
						this.options.mask="20:50";
	                	this.options.mask_options={translation: {'5': {pattern: /[0-5]/},'2': {pattern: /[0-2]/}}};
					//}else{
						//var l10n = _t.database.parameters;
						//var dig="0";
						//var j=(this.digits ? this.digits[1] : 2);
						//for(i=1;i < j;i++)
						//	dig +="0";
	                	//this.options.mask="#0"+l10n.decimal_point+dig;
	                	//this.options.mask_options={reverse: true,maxlength: false};
                	}
                }
                this.options.mask_options.negative = true
            }
        },
        //-END-
        // -Anaelys- Validando tamanho de campos numericos (integer, integer_big, float)
		validate: function() {
			this._super.apply(this, arguments);
        	if(!this.invalid && !this.invisible){
        		value = openerp.web.parse_value(this.$element.find('input').val(), this, 0);
                if(this.field.type == 'integer' && (value > 2147483647 || value < -2147483648)){
                    this.tmpMsg = this.invalidMsg;
                    this.invalidMsg = _t("The value of the field must be between -2147483648 and 2147483647.");
                    this.invalid = true;
                }
                else if(this.field.type == 'integer_big' && (value > 9223372036854775807 || value < -9223372036854775808)){
					this.tmpMsg = this.invalidMsg;
					this.invalidMsg = _t("The value of the field must be between -9223372036854775808 and 9223372036854775807.");
					this.invalid = true;
				}
				else if(this.field.type == 'float'){
					decimal_and_exponent = openerp.df_base_web.utils.get_separated_decimal_exponent(value)
					decimal_number = decimal_and_exponent[0]
					decimal_exponent = decimal_and_exponent[1]
					if (value > 1e+308 || (decimal_exponent != Math.abs(decimal_exponent) &&
											Math.abs(decimal_number) > 1 && Math.abs(decimal_exponent) >= 307)){
						this.tmpMsg = this.invalidMsg;
						this.invalidMsg = _t("The value of the field must be between 1e-307 and 1e+308.");
						this.invalid = true;
					}
				}
           	}
		}
		//-END-
    });

    openerp.web.form.FieldEmail.include({
        init: function () {
            this._super.apply(this, arguments);
            if(!this.regex){
                this.regex = new RegExp("^\\w+(\\.\\w+)*@(\\w+\\.)+[a-z]+$");
            }
        },
        //-Noel-Arreglando bugs de traducciones
        on_button_clicked: function() {
            if (!this.value || !this.is_valid()) {
                this.do_warn(_t("E-mail error"), _t("Can't send email to invalid e-mail address"));
            } else {
                location.href = 'mailto:' + this.value;
            }
        }
    });
    //-END-

    openerp.web.form.FieldSelection.include({
        init: function () {
            this._super.apply(this, arguments);
        },
        update_dom: function() {
	        this._super.apply(this, arguments);
	        var self = this;
	        this.$element.find('option').each(function(index, value){
	        	var val = self.values[index][0];
	        	if(self.options && self.options[val] != undefined){
	        		this.disabled = self.options[val];
	        		if(this.disabled == true && index == self.$element.find('select')[0].selectedIndex){
	        			self.$element.find('select')[0].selectedIndex = -1;
	        		}
	        	}
	        });
	    },
        set_value: function(value) {
            value = value === null ? false : value;
            if((value instanceof Array) && (value[0] instanceof Array)){
                var select = $(this.$element.find('select')[0]);
                select.empty();
                this.values = value;
                var selected = false;
                for (var i = 0, ii = this.values.length; i < ii; i++) {
                    var has_value = this.values[i][0]?this.values[i][0]:this.values[i][1];
                    $("<option value='"+has_value+"'>"+this.values[i][1]+"</option>").appendTo(select);
                    if(this.values[i][2] && this.values[i][2] == true){
                        selected = has_value
                    }
                }
                value = selected;
            }
            this._super(value);
        }
    });

    openerp.web.form.FieldReference.include({
        on_selection_changed: function() {
            this._super.apply(this, arguments);
            var options = this.get_definition_options();
            if (this.reference_ready && options.model_domains) {
                this.m2o.node.attrs.domain = options.model_domains[this.selection.get_value()] || [];
            }
            if (this.reference_ready && options.model_options) {
                this.m2o.options = _.extend(this.m2o.options, options.model_options[this.selection.get_value()] || {});
            }
        },
        update_dom: function() {
            this._super.apply(this, arguments);
            this.selection.readonly = this.readonly;
            this.m2o.readonly = this.readonly;
            this.selection.update_dom(arguments);
            if(this.selection.get_value() != false){
            	this.m2o.update_dom(arguments);
            }
        }
    });

    /*
     * openerp.web.search.ReferenceField =
     * openerp.web.form.FieldReference.extend({ init: function () {
     * this._super.apply(this, arguments); } });
     *
     * openerp.web.search.fields.add('reference',
     * 'openerp.web.search.ReferenceField');
     */

   //Liber -Adicionando uso de las opciones disponibles en jQuery
   	openerp.web.DateTimeWidget.include({
 		init: function(parent) {
 			this._super(parent);
 			//Options attribute
 			if(parent.type && (parent.type=="date" || parent.type=="datetime"))
 				this.options = parent.get_definition_options();
 			else
 				this.options = {};
 			//this.options = parent.get_definition_options() ? parent.get_definition_options() : {};
 			this.options.ui_settings = (this.options && this.options.ui_settings) ? this.options.ui_settings : {};
 		},
   		start: function() {
   			var self = this;
   			this.$input = this.$element.find('input.oe_datepicker_master');

	    	var l10n = _t.database.parameters;
			var dateFormat;
   			switch (self.type_of_date) {
        		case 'datetime':
		           dateFormat = Date.normalizeFormat(openerp.web.strip_raw_chars(l10n.date_format))
		                        + ' ' + Date.normalizeFormat(openerp.web.strip_raw_chars(l10n.time_format));
		            break;
		        case 'date':
		            dateFormat = Date.normalizeFormat(openerp.web.strip_raw_chars(l10n.date_format));
		            break;
		        case 'time':
		            dateFormat = Date.normalizeFormat(openerp.web.strip_raw_chars(l10n.time_format));
		            break;
	    	}
   			this.$input.mask(date_format_to_mask(dateFormat));

   			this.$input_picker = this.$element.find('input.oe_datepicker_container');
   			this.$input.change(this.on_change);
   			//Default datepicker options
   			this.options.ui_settings.onSelect = (this.options.ui_settings.onSelect == undefined) ? this.on_picker_select : this.options.ui_settings.onSelect;
   			this.options.ui_settings.changeMonth = (this.options.ui_settings.changeMonth == undefined) ? true : this.options.ui_settings.changeMonth;
   			this.options.ui_settings.changeYear = (this.options.ui_settings.changeYear == undefined) ? true : this.options.ui_settings.changeYear;
   			this.options.ui_settings.showWeek = (this.options.ui_settings.showWeek == undefined) ? true : this.options.ui_settings.showWeek;
   			this.options.ui_settings.showButtonPanel = (this.options.ui_settings.showButtonPanel == undefined) ? true : this.options.ui_settings.showButtonPanel;
   			this.picker(this.options.ui_settings);

   			this.$element.find('img.oe_datepicker_trigger').click(function() {
   				if (!self.readonly && !self.picker('widget').is(':visible')) {
 					self.picker('setDate', self.value ? openerp.web.auto_str_to_date(self.value) : new Date());
   					self.$input_picker.show();
   					self.picker('show');
   					self.$input_picker.hide();
   				}
   			});
   			this.set_readonly(false);
   			this.value = false;
   		}
   	});
   	//-END-

   	//-Yordan -Agregando validacion para los rangos de fecha
    openerp.web.form.FieldDatetime.include({
    	init: function () {
            this._super.apply(this, arguments);
            var options = this.get_definition_options();
            this.le = str_to_boolean(options.le);
            this.ge = str_to_boolean(options.ge);
            options.ui_settings = options.ui_settings ? options.ui_settings : {}
            this.lessThan = options.lessThan;
            this.greaterThan = options.greaterThan;
            if(this.lessThan==undefined && options.ui_settings.maxDate==0)
      		{
      			this.lessThan = options.ui_settings.maxDate;
      		}
      		if(this.lessThan==0)
      		{
      			options.ui_settings.maxDate = this.lessThan;
  				//Without "le" option
      			if(!this.le)
      				options.ui_settings.maxDate = "-1d";
      		}
  			//Option greaterThan
  			if(this.greaterThan==undefined && options.ui_settings.minDate==0)
  			{
  				this.greaterThan = options.ui_settings.minDate;
  			}
	        if(this.definition_options.greaterThan==0)
	        {
				options.ui_settings.minDate = this.greaterThan;
				//Without "ge" option
				if(!this.ge)
					options.ui_settings.maxDate = "+1d";
  			}
        },
        validate: function() {
        	this._super.apply(this, arguments);
        	self = this;
        	if(!self.invalid && !self.invisible){
        	    function comparer(start, end, msg, equal) {
        	 		if(start && end && (end > start || (!equal && end == start))){
        	 			self.invalid=true;
        	 			if(self.defaultMsg){
        	 				self.invalidMsg = msg;
        	 			}
        			}
        	 	}
        		if(self.lessThan){
        			field = self.view.fields[self.lessThan]
        			if(field)
        				value = !field.invisible ? field.get_value() : false;
        			else
        				value = self.lessThan == "0" ? openerp.web.auto_date_to_str(new Date(), self.type) : self.lessThan;
        			comparer(value, self.get_value(), _t("Must be less than" + (self.le ? " or equal" : "")) + " '" + openerp.web.format_value(value, self) + "'", self.le);
        		}
        		if(self.greaterThan){
        			field = self.view.fields[self.greaterThan];
        			if(field)
        				value = !field.invisible ? field.get_value() : false;
        			else
        				value = self.greaterThan == "0" ? openerp.web.auto_date_to_str(new Date(), self.type) : self.greaterThan;
        			comparer(self.get_value(), value, _t("Must be grater than" + (self.ge ? " or equal" : "")) + " '" + openerp.web.format_value(value, self) + "'", self.ge);
        		}
        	}
        }
    });
    //-END

    //-Reinier Quevedo- Agregando funcionalidad para que el FieldBinaryFile acepte
    // el tipo de archivo que se necesite
    openerp.web.form.FieldBinaryFile.include({
        init: function () {
            this._super.apply(this, arguments);
            this.options = this.get_definition_options();
        },
        //-Liber- Arreglando incompatibilidad con navegadores recientes cuando se realiza un upload
        on_file_change: function(e) {
			window[this.iframe] = this.on_file_uploaded;
			_.extend(window, {id_iframe_up : this.on_file_uploaded});
			if ($(e.target).val() != '') {
				this.$element.find('form.oe-binary-form input[name=session_id]').val(this.session.session_id);
				this.$element.find('form.oe-binary-form').submit();
				this.$element.find('.oe-binary-progress').show();
				this.$element.find('.oe-binary').hide();
			}
		},
        update_dom: function() {
            this._super.apply(this, arguments);
            if(this.options.fileType){
                this.$element.find('input[type=file]').attr('accept', this.options.fileType);
            }
        },
        on_file_uploaded_and_valid: function(size, name, content_type, file_base64) {
            if(this.options.fileType){
                if(jQuery.inArray( content_type,this.options.fileType.split(",")) != -1){
                    this._super.apply(this, arguments);
                }
                else{
                    this.do_warn(_t("File error"),_t("Invalid file type"));
                }
            }
            else{
                this._super.apply(this, arguments);
            }
        },

        //-Anaelys - Arreglando problema (Boton 'Save As') con widget para campos binarios
        set_value: function(value) {
            this._super.apply(this, arguments);
            exist_file = this.view.datarecord[this.name]
            if (!exist_file){
                    this.$element.find('.oe-binary-file-save').hide();
            }
            else {
                this.$element.find('.oe-binary-file-save').show();
            }
        }
    });

    openerp.web.form.FieldBinary.include({
        on_file_change: function(e) {
            this._super.apply(this, arguments);
            this.$element.find('.oe-binary-file-save').hide();
        },
        on_clear: function() {
            this._super.apply(this, arguments);
            this.$element.find('.oe-binary-file-save').hide();
        }
    });
    //-END-

    // Anaelys - Arreglando visualizacion de campos con widgets email
    //y url en vista tipo pagina.
    openerp.web.page.FieldEmailReadonly.include({
        format_value: function (value) {
            if (!value) {
                return ''
            }
            value= this._super.apply(this, arguments);
            return value
        },
    });

    openerp.web.page.FieldUrlReadonly.include({
        set_value: function(value) {
            if (!value) {
                value = ''
                this.$element.find('a').attr('href', value).text(value);
            }
            else {
                this._super.apply(this, arguments);
            }
        }
    });

    // Anaelys - Arreglando problema de filtrado a partir de campo booleano en vista search
    openerp.web.search.BooleanField.include({
        get_value: function () {
            value = openerp.web.search.SelectionField.prototype.get_value.call(this,arguments)
            switch (value) {
                case 'false': return false;
                case 'true': return true;
                default: return null;
            }
        }
    });
    //-END-

    openerp.web.form.FieldMany2Many.include({
        start: function(){
            this._super.apply(this, arguments);
            if(this.node.attrs.options){
                this.options = JSON.parse(this.node.attrs.options);
            } else{
                this.options = {};
            }
        },
        validate: function() {
            this.invalid = false;
            var value = [];
            if(!this.defaultMsg && this.tmpMsg)
            	this.invalidMsg = this.tmpMsg;

            this.invalid = this.required && this.dataset.ids.length === 0;
        },
        is_valid: function() {
            this.validate();
            return this._super();
        },
        load_view: function() {
            var self = this;
            var resultmode = true;
            var modelrelated = self.field.relation;
            var resultdel = true;
            var resultwri = true;

            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultmode = result;
            });

            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'unlink', false]
            }).then(function (result) {
                resultdel = result;
            });

            self.rpc({
                url : '/web/dataset/call',
                async : false
            }, {
                model : 'ir.model.access',
                method : 'check',
                args : [ modelrelated, 'write', false ]
            }).then(function(result) {
                resultwri = result;
            });

            var options = this.get_definition_options();
            //defaults
            selectablef = true;
            deletablef = true;
            addable = true;
            headerf = true;
            addablef = _t("Add");
            sortablef = true;
            reorderablef = true;
            isClarkGablef = true;
            sidebarf = false;

            if(options!=null){
                if(options.selectable === true)selectablef = false;
                if(options.addable === false)addable = false;
                if(options.deletable === false)deletablef = false;
                if(options.header === false)headerf = false;
                if(options.addable === false)addable = false;
                if(options.sortable ===false)sortablef = false;
                if(options.reorderable === false)reorderablef = false;
                if(options.sidebar === true)sidebarf = true;
                if(options.isClarkGable === false)isClarkGablef = false;
            }

            addablef = VF(resultmode,addable)==false?null:_t("Add");
            deletablef = VF(resultdel,deletablef)==false?false:true;
            isClarkGablef = VF(resultwri,isClarkGablef)==false?false:true;

            this.list_view = new openerp.web.form.Many2ManyListView(this, this.dataset, false, {
                //'addable': self.is_readonly() || !addablef ? null : _t("Add"),
                'addable': self.is_readonly()? null : addablef,
                'deletable': self.is_readonly()? false : deletablef,
                'selectable': self.is_readonly()? false : selectablef,
                'isClarkGable': self.is_readonly() ? false : isClarkGablef,
                'header': headerf ? true : false
            });

            var embedded = (this.field.views || {}).tree;
            if (embedded) {
                this.list_view.set_embedded_view(embedded);
            }
            this.list_view.m2m_field = this;
            var loaded = $.Deferred();
            this.list_view.on_loaded.add_last(function() {
                self.initial_is_loaded.resolve();
                loaded.resolve();
            });
            $.async_when().then(function () {
                self.list_view.appendTo($("#" + self.list_id));
            });
            return loaded;
        }
    });

    openerp.web.form.FieldOne2Many.include({
        init: function(view, node) {
            this._super(view, node);
            this.is_loaded = $.Deferred();
            this.initial_is_loaded = this.is_loaded;
            this.is_setted = $.Deferred();
            this.form_last_update = $.Deferred();
            this.init_form_last_update = this.form_last_update;
            this.disable_utility_classes = true;
            this.node = node;
        },
        start: function(){
            this._super.apply(this, arguments);
            if(this.node.attrs.options){
                this.options = JSON.parse(this.node.attrs.options);
            } else{
                this.options = {};
            }
        },
        load_views: function() {
            var self = this;
            var modes = this.node.attrs.mode;
            modes = !!modes ? modes.split(",") : ["tree"];
            var views = [];
            var options = this.get_definition_options();
            selectablef = true;
            deletablef = true;
            headerf = true;
            addablef = _lt("Create");
            sortablef = true;
            reorderablef = true;
            isClarkGablef = true;
            sidebarf = false;

            if(options!=null){
                if(options.selectable == false)selectablef = false;
                if(options.deletable == true)deletablef = true;
                if(options.header == false)headerf = false;
                if(options.addable == false)addablef = false;
                if(options.sortable ==false)sortablef = false;
                if(options.reorderable == false)reorderablef = false;
                if(options.isClarkGable === false)isClarkGablef = false;
                if(options.sidebar == true)sidebarf = true;
            }

            //buscar permisos para hacer estas operaciones
            var modelrelated = this.dataset.model;
            var resultcreate = true;
            var resultdelete = true;

            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultcreate = result;
                //addablef = resultcreate?_lt("Create"):false;
            });

            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'unlink', false]
            }).then(function (result) {
                resultdelete = result;
                //deletablef = resultdelete?true:false;
            });

            var resultwrite = true;

            self.rpc({
                url : '/web/dataset/call',
                async : false
            }, {
                model : 'ir.model.access',
                method : 'check',
                args : [ modelrelated, 'write', false ]
            }).then(function(result) {
                resultwrite = result;

            });
            addablef = VF(resultcreate, addablef) == false ? null : _t("Add");
            deletablef = VF(resultdelete, deletablef) == false ? false : true;
            isClarkGablef = VF(resultwrite, isClarkGablef) == false ? false: true;

            _.each(modes, function(mode) {
                var view = {
                    view_id: false,
                    view_type: mode == "tree" ? "list" : mode,
                    options: {
                        sidebar: sidebarf,
                        selectable: selectablef,
                        header: headerf
                    }
                };
                if(deletablef){
                       view.options.deletable = deletablef;
                }else {
                   view.options.deletable = null;
                }
                if(addablef){
                      view.options.addable = addablef;
                }else {
                    view.options.addable = null;
                }

                if (self.field.views && self.field.views[mode]) {
                    view.embedded_view = self.field.views[mode];
                }

                if(view.view_type === "list") {
                    if(deletablef){
                       view.options.deletable = deletablef;
                    }
                    else{
                       view.options.deletable = null;
                    }

                    view.options.header = headerf;
                    if(addablef){
                        view.options.addable = addablef;
                    } else{
                        view.options.addable = null;
                    }

                    view.options.sortable = sortablef;
                    view.options.reorderable = reorderablef;
                    view.options.isClarkGable = isClarkGablef;

                    if (self.is_readonly()) {
                        view.options.addable = null;
                        view.options.deletable = null;
                        view.options.isClarkGable = false;
                        view.options.selectable = false;
                    }
                } else if (view.view_type === "form") {
                    if (self.is_readonly()) {
                        view.view_type = 'page';
                    }
                    view.options.not_interactible_on_create = true;
                }
                views.push(view);
            });

            this.views = views;
            this.viewmanager = new openerp.web.ViewManager(this, this.dataset, views, {});
            this.viewmanager.template = 'One2Many.viewmanager';
            this.viewmanager.registry = openerp.web.views.extend({
                list: 'openerp.web.form.One2ManyListView',
                form: 'openerp.web.form.One2ManyFormView',
                page: 'openerp.web.PageView'
            });
            var once = $.Deferred().then(function() {
                self.init_form_last_update.resolve();
            });
            var def = $.Deferred().then(function() {
                self.initial_is_loaded.resolve();
            });
            this.viewmanager.on_controller_inited.add_last(function(view_type, controller) {
                if (view_type == "list") {
                    controller.o2m = self;
                    if (self.is_readonly())
                        controller.set_editable(false);
                } else if (view_type == "form" || view_type == 'page') {
                    if (view_type == 'page' || self.is_readonly()) {
                        $(".oe_form_buttons", controller.$element).children().remove();
                    }
                    controller.on_record_loaded.add_last(function() {
                        once.resolve();
                    });
                    controller.on_pager_action.add_first(function() {
                        self.save_any_view();
                    });
                } else if (view_type == "graph") {
                    self.reload_current_view()
                }
                def.resolve();
            });
            this.viewmanager.on_mode_switch.add_first(function(n_mode, b, c, d, e) {
                $.when(self.save_any_view()).then(function() {
                    if(n_mode === "list")
                        $.async_when().then(function() {self.reload_current_view();});
                });
            });
            this.is_setted.then(function() {
                $.async_when().then(function () {
                    self.viewmanager.appendTo(self.$element);
                });
            });

            return def;
        },
        validate: function() {
            this.invalid = false;
            var value = [];
            if(!this.defaultMsg && this.tmpMsg)
            	this.invalidMsg = this.tmpMsg;
            
            this.invalid = this.required && this.dataset.ids.length === 0;
            if (!this.viewmanager || !this.viewmanager.views[this.viewmanager.active_view])
                return;
            var view = this.viewmanager.views[this.viewmanager.active_view].controller;
            if (this.viewmanager.active_view === "form") {
                for (var f in view.fields) {
                    f = view.fields[f];
                    if (!f.is_valid()) {
                        this.invalid = true;
                        return;
                    }
                }
            }
        },
        get_value: function() {
	        var self = this;
	        if (!this.dataset)
	            return [];
	        this.save_any_view();
	        var val = this.dataset.delete_all ? [commands.delete_all()] : [];
	        val = val.concat(_.map(
	            this.dataset.to_delete, function(x) {
	                return commands['delete'](x.id);
	            }
	        ));
	        val = val.concat(_.map(this.dataset.ids, function(id) {
	            var alter_order = _.detect(self.dataset.to_create, function(x) {return x.id === id;});
	            if (alter_order) {
	                return commands.create(alter_order.values);
	            }
	            alter_order = _.detect(self.dataset.to_write, function(x) {return x.id === id;});
	            if (alter_order) {
	                return commands.update(alter_order.id, alter_order.values);
	            }
	            return commands.link_to(id);
	        }));
	        return val;
	    },
	    reload_current_view: function() {
			var self = this;
			return self.is_loaded = self.is_loaded.pipe(function() {
				var active_view = self.viewmanager.active_view;
				if(self.viewmanager.views[active_view] != undefined){
					var view = self.viewmanager.views[active_view].controller;
					if(active_view === "list") {
						return view.reload_content();
					} else if (active_view === "form" || active_view === 'page') {
						if (self.dataset.index === null && self.dataset.ids.length >= 1) {
							self.dataset.index = 0;
						}
						var act = function() {
							return view.do_show();
						};
						self.form_last_update = self.form_last_update.pipe(act, act);
						return self.form_last_update;
					} else if (active_view === "graph") {
						return view.do_search(self.build_domain(), self.dataset.get_context(), []);
					}
				}
			}, undefined);
		}
    });

    openerp.web.form.FieldMany2One.include({
       start: function() {
            //this._super();
            openerp.web.form.Field.prototype.start.call(this, arguments);

            var self = this;
            this.options = self.get_definition_options();
            self.noopen = eval(self.get_definition_options().noopen);
            self.nocreate = eval(self.get_definition_options().nocreate);
            self.nosearch = self.get_definition_options().nosearch;

            this.$input = this.$element.find("input");
            this.$drop_down = this.$element.find(".oe-m2o-drop-down-button");
            this.$menu_btn = this.$element.find(".oe-m2o-cm-button");

            // context menu
            var init_context_menu_def = $.Deferred().then(function(e) {
            var resultmode = true ;
            var modelrelated = self.field.relation;
            var resultmode = true;
            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultmode = result;
            });
            var rdataset = new openerp.web.DataSetStatic(self, "ir.values", self.build_context());
            rdataset.call("get", ['action', 'client_action_relate',
                [[self.field.relation, false]], false, rdataset.get_context()], false, 0)
                    .then(function(result) {
                    self.related_entries = result;

                    var $cmenu = $("#" + self.cm_id);
                    $cmenu.append(QWeb.render("FieldMany2One.context_menu", {widget: self}));
                    var bindings = {};
                    bindings[self.cm_id + "_search"] = function() {
                        if (self.readonly)
                            return;
                        // Preventing the search based on option's configuration @autor:Emilio E del Canal Baez
                        if (self.nosearch && self.nosearch == true)
                            return;
                        // End
                        self._search_create_popup("search");
                    };

                    bindings[self.cm_id + "_create"] = function() {
                        if((self.nocreate && self.nocreate == true) || !resultmode || self.readonly)
                        	return;
                        self._search_create_popup("form");
                    };

                    bindings[self.cm_id + "_open"] = function() {
                        if (!self.value || (self.noopen && self.noopen == true)){
                            return;
                        }
                        var pop = new openerp.web.form.FormOpenPopup(self.view);
                        pop.show_element(
                            self.field.relation,
                            self.value[0],
                            self.build_context(),
                            {
                                title: _t("Open: ") + (self.string || self.name)
                            }
                        );
                        pop.on_write_completed.add_last(function() {
                            self.set_value(self.value[0]);
                        });
                    };
                    _.each(_.range(self.related_entries.length), function(i) {
                        bindings[self.cm_id + "_related_" + i] = function() {
                            self.open_related(self.related_entries[i]);
                        };
                    });
                    var cmenu = self.$menu_btn.contextMenu(self.cm_id, {'noRightClick': true,
                        bindings: bindings, itemStyle: {"color": ""},
                        onContextMenu: function() {
                            if(self.readonly){
                                return false;
                            }
                            if(self.value) {
                                $("#" + self.cm_id + " .oe_m2o_menu_item_mandatory").removeClass("oe-m2o-disabled-cm");
                            } else {
                                $("#" + self.cm_id + " .oe_m2o_menu_item_mandatory").addClass("oe-m2o-disabled-cm");
                            }
                            if (!self.readonly) {
                                $("#" + self.cm_id + " .oe_m2o_menu_item_noreadonly").removeClass("oe-m2o-disabled-cm");
                            } else {
                                $("#" + self.cm_id + " .oe_m2o_menu_item_noreadonly").addClass("oe-m2o-disabled-cm");
                            }
                            // Preventing the search based on options's configuration @autor:Emilio E del Canal Baez
                            if (self.readonly || (self.nosearch && self.nosearch == true)) {  
                                $("#"+self.cm_id+"_search").addClass("oe-m2o-disabled-cm");
                            }else{
                                $("#"+self.cm_id+"_search").removeClass("oe-m2o-disabled-cm");
                            }
                            // End
                            if (self.readonly || (self.noopen && self.noopen == true)) {
                                $("#"+self.cm_id+"_open").addClass("oe-m2o-disabled-cm");
                            }else{
                                $("#"+self.cm_id+"_open").removeClass("oe-m2o-disabled-cm");
                            }
                            if (self.readonly || !resultmode || (self.nocreate && self.nocreate == true)) {
                                $("#"+self.cm_id+"_create").addClass("oe-m2o-disabled-cm");
                            }else{
                                $("#"+self.cm_id+"_create").removeClass("oe-m2o-disabled-cm");
                            }

                            return true;
                        }, menuStyle: {width: "200px"}
                    });
                    $.async_when().then(function() {self.$menu_btn.trigger(e);});
                });
            });
            var ctx_callback = function(e) {init_context_menu_def.resolve(e); e.preventDefault()};
            this.$menu_btn.click(ctx_callback);

            // some behavior for input
            this.$input.keyup(function() {
                if (self.$input.val() === "") {
                    self._change_int_value(null);
                } else if (self.value === null || (self.value && self.$input.val() !== self.value[1])) {
                    self._change_int_value(undefined);
                }
            });
            this.$drop_down.click(function() {
                if (self.readonly)
                    return;
                if (self.$input.autocomplete("widget").is(":visible")) {
                    self.$input.autocomplete("close");
                } else {
                    if (self.value) {
                        self.$input.autocomplete("search", "");
                    } else {
                        self.$input.autocomplete("search");
                    }
                    self.$input.focus();
                }
            });
            var anyoneLoosesFocus = function() {
                if (!self.$input.is(":focus") &&
                        !self.$input.autocomplete("widget").is(":visible") &&
                        !self.value) {
                    if (self.value === undefined && self.last_search.length > 0) {
                        self._change_int_ext_value(self.last_search[0]);
                    } else {
                        self._change_int_ext_value(null);
                    }
                }
            };
            this.$input.focusout(anyoneLoosesFocus);

            var isSelecting = false;
            // autocomplete
            this.$input.autocomplete({
                source: function(req, resp) { self.get_search_result(req, resp); },
                select: function(event, ui) {
                    isSelecting = true;
                    var item = ui.item;
                    if (item.id) {
                        self._change_int_value([item.id, item.name]);
                    } else if (item.action) {
                        self._change_int_value(undefined);
                        item.action();
                        return false;
                    }
                },
                focus: function(e, ui) {
                    e.preventDefault();
                },
                html: true,
                close: anyoneLoosesFocus,
                minLength: 0,
                delay: 0
            });
            // used to correct a bug when selecting an element by pushing 'enter' in an editable list
            this.$input.keyup(function(e) {
                if (e.which === 13) {
                    if (isSelecting)
                        e.stopPropagation();
                }
                isSelecting = false;
            });

        },
        // autocomplete component content handling
        get_search_result: function(request, response) {

            var search_val = request.term;
            var self = this;
            var resultmode = true
            var modelrelated = self.field.relation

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

            if (this.abort_last) {
                this.abort_last();
                delete this.abort_last;
            }
            var dataset = new openerp.web.DataSetStatic(this, this.field.relation, self.build_context());

            dataset.name_search(search_val, self.build_domain(), 'ilike',
                    this.limit + 1, function(data) {
                self.last_search = data;
                // possible selections for the m2o
                var values = _.map(data, function(x) {
                    return {
                        label: _.str.escapeHTML(x[1]),
                        value:x[1],
                        name:x[1],
                        id:x[0]
                    };
                });

                // search more... if more results that max
                if (values.length > self.limit) {
                    values = values.slice(0, self.limit);
                    values.push({label: _t("<em>   Search More...</em>"), action: function() {
                        dataset.name_search(search_val, self.build_domain(), 'ilike'
                        , false, function(data) {
                            self._change_int_value(null);
                            self._search_create_popup("search", data);
                        });
                    }});
                }
                if(!self.nocreate && resultmode){
                        // quick create
                        var raw_result = _(data.result).map(function(x) {return x[1];});
                        if (search_val.length > 0 &&
                            !_.include(raw_result, search_val) &&
                            (!self.value || search_val !== self.value[1])) {
                            values.push({label: _.str.sprintf(_t('<em>   Create "<strong>%s</strong>"</em>'),
                                    $('<span />').text(search_val).html()), action: function() {
                                self._quick_create(search_val);
                            }});
                        }
                        // create...

                        values.push({label: _t("<em>   Create and Edit...</em>"), action: function() {
                            self._change_int_value(null);
                            self._search_create_popup("form", undefined, {"default_name": search_val});
                        }});
                }
                response(values);
            });
            this.abort_last = dataset.abort_last;
        },
        _search_create_popup: function(view, ids, context) {
            var self = this;
            var resultmode = true
            var modelrelated = self.field.relation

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
            var opts = this.get_definition_options();
            if(self.options.list_view_options){
                opts['list_view_options'] = self.options.list_view_options;
            }
            if(self.options.form_view_options){
                opts['form_view_options'] = self.options.form_view_options;
            }

            var list_view_options = _.extend({
                'addable' : self.nocreate?null: resultmode? _t("Add") : null
            }, opts['list_view_options'] || {});
            if(list_view_options['view_id']){
                var view_id = false;
                var splitted = list_view_options['view_id'].split('.');
                self.rpc({
                    url: '/web/dataset/call',
                    async: false
                }, {
                    model: 'ir.model.data',
                    method: 'get_object_reference',
                    args: [splitted[0], splitted[1]]
                }).then(function (result) {
                    view_id = result[1];
                });
                list_view_options['view_id']=view_id;
            }
            var list_domain = false;
            var list_context = this.build_context();
            if(list_view_options['context']){
                list_context.add(new openerp.web.CompoundContext(list_view_options['context'] || {}));
            }

            if(list_view_options['domain']){
                list_domain = list_view_options['domain'];
                self.rpc({
                    url: '/web/tools/build_domain',
                    async: false
                }, {
                    domain: list_domain
                }, function (domain) {
                    list_domain = new openerp.web.CompoundDomain(domain);
                    var eval_context = _.extend(self._build_view_fields_values(), self.view.dataset.context);
                    list_domain.set_eval_context(eval_context);
                });
            } else{
                list_domain = this.build_domain();
            }
            var pop = new openerp.web.form.SelectCreatePopup(this);
            pop.select_element(
                self.field.relation,
                {
                    title: (view === 'search' ? _t("Search: ") : _t("Create: ")) + (this.string || this.name),
                    initial_ids: ids ? _.map(ids, function(x) {return x[0]}) : undefined,
                    initial_view: view,
                    disable_multiple_selection: true,
                    list_view_options: list_view_options
                },
                list_domain,
                list_context
            );
            pop.on_select_elements.add(function(element_ids) {
                var dataset = new openerp.web.DataSetStatic(self, self.field.relation, self.build_context());
                dataset.name_get([element_ids[0]], function(data) {
                    self._change_int_ext_value(data[0]);
                });
            });
        }
    });

    openerp.web.form.WidgetNotebook = openerp.web.form.WidgetNotebook.extend({
	    start: function() {
	        var self = this;
	        this._super.apply(this, arguments);
	        this.$element.find('> ul > li').each(function (index, tab_li) {
	            var page = self.pages[index],
	                id = _.uniqueId(self.element_name + '-');
	            if(page.node.attrs.options){
	            	page.options = JSON.parse(page.node.attrs.options);
	            }
	            page.element_id = id;
	            $(tab_li).find('a').attr('href', '#' + id);
	        });
	        this.$element.find('> div').each(function (index, page) {
	            page.id = self.pages[index].element_id;
	        });
	        this.$element.tabs();
	        this.view.on_button_new.add_first(this.do_select_first_visible_tab);
	        this.view.on_form_changed.add_last(this.do_select_focued_tab);
	        if (openerp.connection.debug) {
	            this.do_attach_tooltip(this, this.$element.find('ul:first'), {
	                gravity: 's'
	            });
	        }
	    },
	    do_select_focued_tab: function() {
	        var compute_domain = openerp.web.form.compute_domain;
	        for (var i = 0; i < this.pages.length; i++) {
	            var page = this.pages[i];
	            if(page.options){
		            if (page.options.default_focus === true) {
		                this.$element.tabs('select', page.index);
		                break;
		            } else{
		            	if(page.options.modifiers.default_focus){
		            		var focus = compute_domain(page.options.modifiers.default_focus, this.view.fields);
		            		if(focus === true){
		            			this.$element.tabs('select', page.index);
		                		break;
		            		}
		            	}

		            }
		        }
	        }
	    }
	});

	// Liber- Chequeando permisos antes de mostrar el campo many2one en
    //          las vistas page. Da error cuando no se tiene permiso de lectura
    //          en el modelo relacionado. Es posible que este chequeo sean necesario
    //          para otros componentes.
    openerp.web.page.FieldMany2OneReadonly.include({
        set_value: function (value) {
            value = value || null;
            this.invalid = false;
            var self = this;
            this.value = value;
            self.update_dom();
            self.on_value_changed();
            var real_set_value = function(rval) {
                self.value = rval;
                var link = self.$element.find('a')
                     .unbind('click')
                     .text(rval ? rval[1] : '');
                //Chequeando los permisos para el "read"
                if(self.value != null){
                    self.rpc('/web/dataset/call',{
                        model: self.field.relation,
                        method: 'read',
                        args: [[self.value[0]]]
                    }, function(a) {
                        link.click(function() {
                            self.do_action({
                                type: 'ir.actions.act_window',
                                res_model: self.field.relation,
                                res_id: self.value[0],
                                context: self.build_context(),
                                views: [[false, 'page'], [false, 'form']],
                                target: 'current'
                            });
                            return false;
                        });
                    }, function(a,b){
                        a.preventDialog = true;
                        self.get_clean_link(link);
                    });
                }
            }
            if (value && !(value instanceof Array)) {
                new openerp.web.DataSetStatic(
                        this, this.field.relation, self.build_context())
                    .name_get([value], function(data) {
                        real_set_value(data[0]);
                });
            } else {
                $.async_when().then(function() {real_set_value(value);});
            }
        },
        get_clean_link: function(link){
            link.removeClass('oe_form_uri').css({
                'vertical-align': 'middle',
                'padding-top': '3px',
                'font-size': '90%',
                'color': '#222',
                'cursor': 'text',
                'line-height': '12px',
                'text-decoration': 'none',
            }).click(function (){return false});
        }
    });
    //-END-

};
