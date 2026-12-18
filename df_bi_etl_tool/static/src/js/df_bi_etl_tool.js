openerp.df_bi_etl_tool = function (openerp) {
    var _t = openerp.web._t, _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;

    //Transformation Object
    var Transformation = openerp.web.Class.extend({
        init:function (id, type, name, description, nodos, source_nodes, target_nodes, relations, connections, cron_id) {
            this.id = id ? this.id = id : null;
            this.type = type ? this.type = type : "";
            //states new, saved, changed
            this.state = 'new';
            this.name = name ? this.name = name : 'untitled';
            this.description = this.description ? this.description : 'no description';
            this.nodos = nodos ? this.nodos = nodos : [];
            this.relations = relations ? this.relations = relations : [];
            this.connections = connections ? this.connections = connections : [];
            this.cron_id = cron_id ? this.cron_id = cron_id : 0;
            this.currentjsPlumbObj = jsPlumb.getInstance({
                Endpoint:["Blank"],
                tooltip:"Click to delete connection",
                HoverPaintStyle:{
                    strokeStyle:"red",
                    lineWidth:2.5
                },
                ConnectionOverlays:[
                    ["PlainArrow", {
                        location:1,
                        width:10,
                        length:6
                    }],
                    [ "Label", {
                        location:0.5,
                        id:"label",
                        cssClass:"aLabel ui-icon ui-icon-trash"
                    }]
                ]
            });
        },

        //Update transformation attrs
        load_attrs:function (attrs) {
            this.id = attrs['id'];
            this.name = attrs['name'];
            this.description = attrs['description'];
            this.nodos = attrs['nodos'];
            this.relations = eval(attrs['relations']);
            this.state = attrs['state'];
            this.connections = attrs['connections'];
            this.type = attrs['type'];
            this.currentjsPlumbObj = jsPlumb.getInstance({
                Endpoint:["Blank"],
                tooltip:"Click to delete connection",
                HoverPaintStyle:{
                    strokeStyle:"red",
                    lineWidth:2.5
                },
                ConnectionOverlays:[
                    ["PlainArrow", {
                        location:1,
                        width:10,
                        length:6
                    }],
                    [ "Label", {
                        location:0.5,
                        id:"label",
                        cssClass:"aLabel ui-icon ui-icon-trash"
                    }]
                ]
            });
        },

        //Get transformation attrs
        get_transf_data:function () {
            return {
                'id':this.id,
                'name':this.name,
                'description':this.description,
                'state':this.state,
                'nodos':this.nodos,
                'relations':this.relations,
                'connections':this.connections,
                'type':this.type
            }
        }
    });

    //Close help
    var close_help = function () {
        $('#etl-help').click(function () {
            $('#etl-help').hide();
            $('#etl-container').show();
        });
    };

    openerp.web.client_actions.add('df.bi.etl.tools.ui', 'openerp.df_bi_etl_tool.Widget');

    openerp.df_bi_etl_tool.Widget = openerp.web.View.extend({
        template:'template_jsPlumb',
        init:function () {
            this.ptable = null;

        },
        start:function () {
            //redimensionar el area de diseño
            var self = this;
            $(document).ready(function () {
                var parent_height = $('#etl-right').outerHeight() - $('#etl-right-header').outerHeight();
                $('#etl-right-content').css('height', parent_height);
                var siblings_height_array = $('#etl-bottom-content').siblings().map(function () {
                    return $(this).outerHeight();
                }).get();
                var siblings_height = 0;
                for (var i = 0; i < siblings_height_array.length; i++) {
                    siblings_height += siblings_height_array[i];
                }
                ;
                $('#etl-bottom-content').css('height', function () {
                    return(parent_height - siblings_height - 9);
                });
                
            });

            close_help();
            this.model = "df.bi.etl.tool";
            this.currentTransformation = new Transformation();
            self.load_etl_events();
            self.design_elements();
            self.droppable_area();
            self.disabled_enabled_buttons();
            self.listen_transf(true);
            self.listen_job(true);
            $("#etl-save-log-div").attr('title', _t('No log to save'));
            $("#etl-log-palette > a").removeAttr('href');
            $('.oe_toggle_secondary_menu>span').click(function(){
            	try{self.currentTransformation.currentjsPlumbObj.repaintEverything();}
                catch(e){
                    console.log(e.message);
                }
            });
            $('#etl-bottom-content').scroll(function(){
                try{self.currentTransformation.currentjsPlumbObj.repaintEverything();}
                catch(e){
                    console.log(e.message);
                }
            });
        },

        init:function (parent) {
            this._super(parent);
        },

        /*
         *Get nodes datas
         :param sender: jquery selector.
         :param enabled: set enable or disable the element.
         :param hover_text: hover text to display in attr title.
         */
        disable_enable:function (sender, enabled, hover_text) {
            var self = this;
            if (enabled)
                sender.removeClass('button_disabled').addClass('button_enabled');
            else
                sender.removeClass('button_enabled').addClass('button_disabled');
            sender.attr('title', hover_text);
            sender.unbind('click');
            if (enabled)
                sender.click(function () {
                    self.event_manager(this);
                });
        },

        /*
        * Set module elements enable or disable
        * */
        disabled_enabled_buttons:function () {
            var self = this;
            //Always Enabled
            self.disable_enable($('#etl-help-div'), true, _t('Help'));
            self.disable_enable($('#etl-new-div'), true, _t('Clear'));

            //Save
            t_sender = $('#etl-save-div');
            type = self.currentTransformation.type;
            controller = type != "";
            switch (self.currentTransformation.state) {
                case 'saved':
                    self.disable_enable(t_sender, false, _t('No Changes to save'));
                    break;
                case 'new':
                    self.disable_enable(t_sender, (true & controller), _t('Save') + ' ' + _t(type));
                    break;
                case 'changed':
                    self.disable_enable(t_sender, true, _t('Save') + ' ' + _t(type));
                    break;
            }

            j_sender = $('#etl-save-job-div');
            hover_text = true ? hover_text = _t('Save job') : _t('No job to save');
            self.disable_enable(j_sender, true, hover_text);
            //open
            $.when(new openerp.web.Model('df.bi.etl.tool.transformation').get_func("exist_transformation")().pipe(function (result) {
                enabled_button = result;
                sender = $('#etl-open-div');
                hover_text = enabled_button ? hover_text = _t('Open transformation') : _t('No transformation to open');
                self.disable_enable(sender, enabled_button, hover_text);
            }));
            $.when(new openerp.web.Model('df.bi.etl.tool.jobs').get_func("exist_job")().pipe(function (result) {
                enabled_button = result;
                sender = $('#etl-open-job-div');
                hover_text = enabled_button ? hover_text = _t('Open Job') : _t('No job to open');
                self.disable_enable(sender, enabled_button, hover_text);
            }));
            //execute
            execute = $('#etl-execute-div');
            controller = self.currentTransformation.id != null & self.currentTransformation.type != "";
            switch (type) {
                case 'transformation':
                    hover_text = controller ? hover_text = _t('Execute Transformation') : _t('No transformation to execute');
                    break;
                case 'job':
                    hover_text = controller ? hover_text = _t('Execute Job') : _t('No Job to execute');
                    break;
                default:
                    hover_text = _t("Execute");
                    break;
            }
            self.disable_enable(execute, controller, hover_text);
            self.load_state();
            //preview
            sender = $("#preview");
            enabled_button = self.currentTransformation.state == 'saved' & self.currentTransformation.type == 'transformation';
            if(self.currentTransformation.type == 'job'){
                hover_text = _t('No avaiable for jobs');
            }else{
                hover_text = enabled_button ? hover_text = _t('Preview stream') : _t('Required to save ' + self.currentTransformation.type)
            }
            self.disable_enable(sender, enabled_button, hover_text);
            //edit
            switch (type) {
                case 'transformation':
                    $.when(new openerp.web.Model('df.bi.etl.tool.transformation').get_func("exist_transformation")().pipe(function (result) {
                        enabled_button = result & self.currentTransformation.id != null;
                        edit = $('#etl-edit-div');
                        hover_text = enabled_button ? hover_text = _t('Edit transformation') : _t('No transformation to edit');
                        self.disable_enable(edit, enabled_button, hover_text);
                    }));
                    break;
                case 'job':
                    $.when(new openerp.web.Model('df.bi.etl.tool.jobs').get_func("exist_job")().pipe(function (result) {
                        enabled_button = result & self.currentTransformation.id != null;
                        edit = $('#etl-edit-div');
                        hover_text = enabled_button ? hover_text = _t('Edit Job') : _t('No Job to edit');
                        self.disable_enable(edit, enabled_button, hover_text);
                    }));
                    break;
                default:
                    self.disable_enable($('#etl-edit-div'), false, _t("Nothing to edit"));
                    break;
            }
        },

        /*
        * Load transformation state
        */
        load_state:function () {
            $('#widget-information ul li.oe-arrow-list-selected').removeClass('oe-arrow-list-selected');
            switch (this.currentTransformation.state) {

                case 'new' :
                    $('#new').addClass('oe-arrow-list-selected');
                    break;
                case 'saved':
                    $('#saved').addClass('oe-arrow-list-selected');
                    break;
                case 'changed' :
                    $('#unsaved').addClass('oe-arrow-list-selected');
                    break;
            }
        },

        /*
        * Open transformation from Resources Management
        @param init: initialize the method or not.
        @param id: transformation id.
        */
        listen_transf:function (init, id) {
            var self = this;
            $('#etl-bottom-content').removeData();
            $('#etl-bottom-content').html("");
            $('#etl-bottom-content-info').removeData();
            $('#etl-bottom-content-info').html("");
            $.when(new openerp.web.Model("df.bi.etl.tool.transformation").get_func("load_transformation_type")(id).pipe(function (result) {
                    if (result) {
                        self.currentTransformation.load_attrs(result);
                        var openInstance = self.currentTransformation.currentjsPlumbObj;
                        self.load_state();
                        self.disabled_enabled_buttons();
                        if (self.currentTransformation.nodos.length > 2) {
                            var nodos = self.currentTransformation.nodos;
                            nodos = nodos.split("[")[1];
                            nodos = nodos.split("]")[0];
                            var lista_nodos = nodos.split(",");
                            for (var int = 0; int < lista_nodos.length; int++) {
                                var nodo = lista_nodos[int].split("'")[1];
                                nodo = nodo.split("'")[0];
                                var nodo_name = nodo.split("+")[0];
                                var nodo_id_name = int + 1;
                                if (nodo_name.split("-")[1]) {
                                    nodo_id_name = "-" + nodo_name.split("-")[1];
                                }
                                var nodo_id = nodo.split("+")[1];
                                nodo_id = nodo_id.split("||")[0];
                                var nodo_position = nodo.split("||")[1];
                                var nodo_left = nodo_position.split("--")[0];
                                var nodo_top = nodo_position.split("--")[1];
                                nodo_left = nodo_left.split(":")[0];
                                nodo_top = nodo_top.split(":")[0];
                                var nodo_label = nodo.split(":")[1];
                                nodo_name = nodo_name.split("-")[0];
                                /*REVISAR ESTO PARA CARGAR NODOS LLENOS*/
                                $("#etl-bottom-content").append(self.get_node(nodo_name));
                                $('[name = "' + nodo_name + '"]').attr('id', '' + nodo_id + '');
                                $("#" + nodo_id).attr('name', '' + nodo_name + nodo_id_name + '');
                                $("#" + nodo_id).css('left', '' + nodo_left + '');
                                $("#" + nodo_id).css('top', '' + nodo_top + '');
                                $("#" + nodo_id).find("div[id^='label']").attr("id", 'label_' + nodo_name + '_' + nodo_id.split("-")[1] + '');
                                $("#" + nodo_id).find("div[id^='label']").html(self.edit_label_name(nodo_label));
                            }
                        }

                        if (self.currentTransformation.relations.length > 0) {
                            var relations = self.currentTransformation.relations;
                            for (var int2 = 0; int2 < relations.length; int2++) {
                                var nodoOrigen = relations[int2].split("|")[0];
                                var nodoDestino = relations[int2].split("|")[1];
                                try {
                                    var e0 = openInstance.addEndpoint(nodoOrigen, {
                                        endpoint:"Blank",
                                        anchor:"Continuous"
                                    });
                                }
                                catch (e) {
                                    console.log(e.message);
                                }
                                var e1 = openInstance.addEndpoint(nodoDestino, {
                                    endpoint:"Blank",
                                    anchor:"Continuous"
                                });
                                try {
                                    openInstance.connect({
                                        source:e0,
                                        target:e1,
                                        paintStyle:{
                                            lineWidth:2.5,
                                            strokeStyle:"#000"
                                        },
                                        container:$("#etl-bottom-content"),
                                        anchor:"Continuous",
                                        overlays:[
                                            ["PlainArrow", {
                                                location:1,
                                                width:10,
                                                length:6
                                            }]
                                        ],
                                        connector:["Straight"]
                                    });
                                }
                                catch (err) {
                                    console.log(err.message);
                                }
                            }
                        }
                        self.load_etl_events();
                        self.bindeo_nodos();
                        self.connector_jsPlumb(openInstance);
                        self.currentTransformation.currentjsPlumbObj = openInstance;
                        $('#etl-jobs-div ul>li').draggable('disable');
                        self.currentTransformation.state = 'saved';
                        self.load_state();
                        self.disabled_enabled_buttons();
                        self.close_transf(id)
                        $("#etl-save-log-div").attr('title', _t('No log to save'));
                        $("#etl-log-palette > a").removeAttr('href');
                    }

                }

            ));
        },

        /*
        Set transformation state to saved
        @param id: transformation id.
        */
        close_transf:function (id) {
            $.when(new openerp.web.Model('df.bi.etl.tool.transformation').get_func("load_transformation_type_saved")(id).pipe(function (result) {

            }));
        },

        /*
         * Open job from Resources Management
         @param init: initialize the method or not.
         @param id: job id.
         */
        listen_job:function (init, id) {
            var self = this;
            $('#etl-bottom-content').removeData();
            $('#etl-bottom-content').html("");
            $('#etl-bottom-content-info').removeData();
            $('#etl-bottom-content-info').html("");
            new openerp.web.Model("df.bi.etl.tool.jobs").get_func("load_job_type")(id).pipe(function (result) {
                if (result) {
                    self.currentTransformation.load_attrs(result);
                    var openInstance = self.currentTransformation.currentjsPlumbObj;
                    self.load_state();
                    self.disabled_enabled_buttons();
                    if (self.currentTransformation.nodos.length > 2) {
                        var nodos = self.currentTransformation.nodos;
                        nodos = nodos.split("[")[1];
                        nodos = nodos.split("]")[0];
                        var lista_nodos = nodos.split(",");
                        for (var int = 0; int < lista_nodos.length; int++) {
                            var nodo = lista_nodos[int].split("'")[1];
                            nodo = nodo.split("'")[0];
                            var nodo_name = nodo.split("+")[0];
                            var nodo_id_name = ""
                            if (nodo_name.split("-")[1]) {
                                nodo_id_name = "-" + nodo_name.split("-")[1];
                            }
                            var nodo_id = nodo.split("+")[1];
                            nodo_id = nodo_id.split("||")[0];
                            var nodo_position = nodo.split("||")[1];
                            var nodo_left = nodo_position.split("--")[0];
                            var nodo_top = nodo_position.split("--")[1];
                            nodo_left = nodo_left.split(":")[0];
                            nodo_top = nodo_top.split(":")[0];
                            var nodo_label = nodo.split(":")[1];
                            nodo_name = nodo_name.split("-")[0];
                            /*REVISAR ESTO PARA CARGAR NODOS LLENOS*/
                            $("#etl-bottom-content").append(self.get_node(nodo_name));
                            $('[name = "' + nodo_name + '"]').attr('id', '' + nodo_id + '');
                            $("#" + nodo_id).attr('name', '' + nodo_name + nodo_id_name + '');
                            $("#" + nodo_id).css('left', '' + nodo_left + '');
                            $("#" + nodo_id).css('top', '' + nodo_top + '');
                            $("#" + nodo_id).find("div[id^='label']").attr("id", 'label_' + nodo_name + '_' + nodo_id.split("-")[1] + '');
                            $("#" + nodo_id).find("div[id^='label']").html(nodo_label);
                        }
                    }
                    if (self.currentTransformation.relations.length > 0) {
                        var relations = self.currentTransformation.relations;
                        for (var int2 = 0; int2 < relations.length; int2++) {
                            var nodoOrigen = relations[int2].split("|")[0];
                            var nodoDestino = relations[int2].split("|")[1];
                            var e0 = openInstance.addEndpoint(nodoOrigen, {
                                endpoint:"Blank",
                                anchor:"Continuous"
                            });
                            var e1 = openInstance.addEndpoint(nodoDestino, {
                                endpoint:"Blank",
                                anchor:"Continuous"
                            });
                            openInstance.connect({
                                source:e0,
                                target:e1,
                                paintStyle:{
                                    lineWidth:2.5,
                                    strokeStyle:"#000"
                                },
                                container:$("#etl-bottom-content"),
                                anchor:"Continuous",
                                overlays:[
                                    ["PlainArrow", {
                                        location:1,
                                        width:10,
                                        length:6
                                    }]
                                ],
                                connector:["Straight"]
                            });
                        }
                    }
                    self.load_etl_events();
                    self.bindeo_nodos();
                    self.connector_jsPlumb(openInstance);
                    self.currentTransformation.currentjsPlumbObj = openInstance;
                    self.load_state();
                    self.disabled_enabled_buttons();
                    $('#etl-output-div ul>li').draggable('disable');
                    $('#etl-input-div ul>li').draggable('disable');
                    $('#etl-transform-div ul>li').draggable('disable');
                    self.currentTransformation.state = 'saved';
                    self.close_job(id);
                    $("#etl-save-log-div").attr('title', _t('No log to save'));
                    $("#etl-log-palette > a").removeAttr('href');
                }
            });
        },

        /*
         Set job state to saved
         @param id: job id.
         */
        close_job:function (id) {
            $.when(new openerp.web.Model('df.bi.etl.tool.jobs').get_func("load_job_type_saved")(id).pipe(function (result) {
            }));
        },

        /*
        Create popup to open transformation
        * */
        _search_create_popup_transformation:function (view, ids, context) {
            var self = this;
            var resultmode = true;
            var modelrelated = 'df.bi.etl.tool.transformation';
            self.rpc({
                url:'/web/dataset/call',
                async:false
            }, {
                model:'ir.model.access',
                method:'check',
                args:[modelrelated, 'create', false]
            }).then(function (result) {
                    resultmode = result
                });
            var pop = new openerp.web.form.SelectCreatePopup(this);
            pop.select_element(modelrelated, {
                    title:_t("Open: ") + _t('Transformation'),
                    initial_ids: ids,
                    initial_view: view,
                    disable_multiple_selection: true,
                    list_view_options:{
                        // records can be selected one by one
                        'selectable':false,
                        // list rows can be deleted
                        'deletable':true,
                        // whether the column headers should be displayed
                        'header':true,
                        // display addition button, with that label
                        'addable':null,
                        // whether the list view can be sorted, note that once a view has been
                        // sorted it can not be reordered anymore
                        'sortable':false,
                        // whether the view rows can be reordered (via vertical drag & drop)
                        'reorderable':false,
                        // display an edit icon linking to form view
                        'isClarkGable':false,

                        'limit':10
                    }
                }, [],
                //self.build_domain(),
                //new openerp.web.CompoundContext(self.build_context(), context || {})
                {
                });
            pop.on_select_elements.add(function (element_ids) {
                $('#etl-bottom-content').removeData();
                $('#etl-bottom-content').html("");
                $('#etl-bottom-content-info').removeData();
                $('#etl-bottom-content-info').html("");
                self.open_transf(element_ids[0]);
            });
            pop.dataset.on_unlink.add(function (element_ids) {
				
				if (self.currentTransformation.id == element_ids[0]) {
                    self.clear_workspace();
                }
                return new openerp.web.Model(modelrelated).get_func("delete_transformation")(element_ids[0]);
            });
        },

        /*
        Create popup to open job
        * */
        _search_create_popup_job:function (view, ids, context) {

            var self = this;
            var resultmode = true
            var modelrelated = 'df.bi.etl.tool.jobs'
            self.rpc({
                url:'/web/dataset/call',
                async:false
            }, {
                model:'ir.model.access',
                method:'check',
                args:[modelrelated, 'create', false]
            }).then(function (result) {
                    resultmode = result
                });
            var pop = new openerp.web.form.SelectCreatePopup(this);
            pop.select_element(modelrelated, {
                    title:_t("Open: ") + _t('Job'),
                    initial_ids:undefined,
                    initial_view:view,
                    disable_multiple_selection:true,
                    list_view_options:{
                        // records can be selected one by one
                        'selectable':false,
                        // list rows can be deleted
                        'deletable':true,
                        // whether the column headers should be displayed
                        'header':true,
                        // display addition button, with that label
                        'addable':null,
                        // whether the list view can be sorted, note that once a view has been
                        // sorted it can not be reordered anymore
                        'sortable':false,
                        // whether the view rows can be reordered (via vertical drag & drop)
                        'reorderable':false,
                        // display an edit icon linking to form view
                        'isClarkGable':false,

                        'limit':10
                    }
                }, [],
                {
                });
            pop.on_select_elements.add(function (element_ids) {
                $('#etl-bottom-content').removeData();
                $('#etl-bottom-content').html("");
                $('#etl-bottom-content-info').removeData();
                $('#etl-bottom-content-info').html("");
                self.open_job(element_ids[0]);
            });
            pop.dataset.on_unlink.add(function (element_ids) {

                if (self.currentTransformation.id == element_ids[0]) {
                    self.clear_workspace();
                }
                return new openerp.web.Model(modelrelated).get_func("delete_element")(element_ids[0]);
            });
        },

        /*
        Event manager to bind all buttons functions
        @param sender: jquery selector.
        * */
        event_manager:function (sender) {
            var self = this;
            var type = self.currentTransformation.type;
            var name = self.currentTransformation.name;
            switch ($(sender).attr('id')) {
                case 'etl-new-div':

                    switch (self.currentTransformation.state) {
                        case 'saved':
                            self.clear_workspace();
                            break;
                        case 'new':
                            if (self.exist_nodes()) {
                                self.question_popup('new', type, name);
                            } else {
                                self.clear_workspace();
                            }
                            ;
                            break;
                        default:
                            self.question_popup('new', type, name);
                            break;
                    }
                    break;
                case 'etl-open-div':

                    switch (self.currentTransformation.state) {
                        case 'saved':
                            self._search_create_popup_transformation("search");
                            break;
                        case 'new':
                            if (self.exist_nodes()) {
                                self.question_popup('open_transf', type, name);
                            } else {
                                self._search_create_popup_transformation("search");
                            }
                            ;
                            break;
                        case 'changed':
                            self.question_popup('open_transf', type, name);
                            break;
                    }
                    break;
                case 'etl-open-job-div' :
                    switch (self.currentTransformation.state) {
                        case 'saved':
                            self._search_create_popup_job("search");
                            break;
                        case 'new':
                            if (self.exist_nodes()) {
                                self.question_popup('open_job', type, name);
                            } else {
                                self._search_create_popup_job("search");
                            }
                            ;
                            break;
                    }
                    break;
                case 'etl-save-div':
                    switch (self.currentTransformation.type) {
                        case 'transformation':
                            self.save_transform();
                            break;
                        case 'job':
                            self.main_save_job();
                            break;
                    }
                    break;
                case 'etl-execute-div':
                    $('#oe_loading').show();
                    switch (self.currentTransformation.type) {
                        case 'transformation':
                            if (self.currentTransformation.state == 'changed') {
                                self.question_popup('execute', self.currentTransformation.type, self.currentTransformation.name);
                            } else {
                                self.execute_brewery_transformation(self.currentTransformation.id);
                            }
                            break;
                        case 'job':
                            $.when(new openerp.web.Model(this.model + ".jobs").get_func("execute_job")(self.currentTransformation.id).pipe(function (result) {
                                self.log_info(self.currentTransformation.name);
                            }));
                            break;
                    }
                    break;

                case 'preview':
                    self.preview_dialog();
                    break;

                case 'etl-help-div':
                    console.log(this.currentTransformation.currentjsPlumbObj.getAllConnections());
                    $('#etl-container').hide();
                    $('#etl-help').show();
                    $("#etl-slides").cycle({
                        timeout:2000
                    });
                    break;
                case 'etl-edit-div' :
                    switch (self.currentTransformation.type) {
                        case 'transformation':
                            self.get_view_form_edit_transform();
                            break;
                        case 'job':
                            self.get_view_form_edit_job();
                            break;
                    }
                    break;
                default:
                    $(sender).unbind('click');
            }
        },

//------------------ Design elements function ---------------------//

        design_elements:function () {

            var icons = {
                header:"ui-icon-circle-triangle-e",
                headerSelected:"ui-icon-circle-triangle-s"
            };
            var stop = false;
            $("#accordion h2").click(function (event) {
                if (stop) {
                    event.stopImmediatePropagation();
                    event.preventDefault();
                    stop = false;
                }
            });
            $('#etl-left-content').accordion({
                header:'h2',
                icons:icons,
                collapsible:true
            }).sortable({
                    cancel:'.ui-accordion-content-active',
                    axis:"y",
                    handle:"h2",
                    stop:function (event, ui) {
                        stop = true;
                    },
                    containment:'parent'
                });
            $('.ui-accordion-content').css('overflow', 'visible').css('background', 'none').css('height', 'auto').css('width', 'auto').css('border', 'none');
            copy = 1;
            $('#etl-left ul>li').draggable({
                helper:'clone',
                start:function (event, ui) {

                    var clone = $(ui.helper);
                    clone.css('width', $(this).css('width'));
                    clone.css('height', $(this).css('height'));
                }
            });
        },

        /*
        Bind all nodes functions
        * */
        bindeo_nodos:function () {
            var self = this;
            $('.w').unbind('dblclick');
            $('.w').unbind('drag');
            $('.w', this.$element).dblclick(function () {
                var id = $(this).attr('id');
                var attr_name = $(this).attr('name');
                var sw_name = attr_name.split('-')[0];
                if (attr_name.split('-').length < 2) {
                    if (parseInt(attr_name.substring(attr_name.length - 1))) {
                        sw_name = attr_name.slice(0, -1);
                    }
                }
                switch (sw_name) {
                    case 'csv_source':
                        self.get_view_form_csv_source(id);
                        break;
                    case 'date_generator':
                        self.get_view_form_date_generator(id);
                        break;
                    case 'sql_source':
                        self.get_view_form_sql_source(id);
                        break;
                    case 'csv_target':
                        self.get_view_form_csv_target(id);
                        break;
                    case 'sql_target':
                        self.get_view_form_sql_target(id);
                        break;
                    case 'derive':
                        self.get_view_form_derive(id);
                        break;
                    case 'select':
                        self.get_view_form_select_value(id);
                        break;
                    case 'cache':
                        self.get_view_form_clear_cache(id);
                        break;
                    case 'fil':
                        self.get_view_form_filter(id);
                        break;
                    case 'start':
                        js = this;
                        var view_id = 0;
                        new openerp.web.Model("df.bi.etl.tool.transformation").get_func("view_start")().pipe(function (result) {
                            view_id = result;
                            var js_id = $(js).attr('id');
                            self.get_view_form_start_job(js_id, view_id);
                        });
                        break;
                    case 'transf':
                        self.get_view_form_node_transf(id)
                        break;
                    case 'job':
                        self.get_view_form_node_job(id)
                        break;
                }
            });
            $('.w').click(function (ev) {
                $('.w').removeClass('node_selected');
                $(this).addClass('node_selected');
                ev.stopPropagation();
            });
            $('.w').parent().click(function () {
                $('.w').removeClass('node_selected');
            });
        },

        /*
        Droppable area configurations
        */
        droppable_area:function () {
            var self = this;
            $('#etl-bottom-content').droppable({
                accept:'#etl-left ul>li',
                hoverClass:'node_selected',
                drop:function (ev, ui, using) {

                    $('#oe_loading').hide();

                    var pos = ui.draggable.position();
                    var id = ui.draggable.attr('id');

                    copy = copy + self.get_div_counter(id);

                    if (id == 'sql_source' || id == 'csv_source' || id == 'date_generator' || id == 'cache' || id == 'fil' || id == 'derive' || id == 'select' || id == 'sql_target' || id == 'csv_target') {
                        self.currentTransformation.type = 'transformation';
                        $('#etl-jobs-div ul>li').draggable('disable');
                    }
                    if (id == 'start' || id == 'transf' || id == 'job') {
                        self.currentTransformation.type = 'job';
                        $('#etl-output-div ul>li').draggable('disable');
                        $('#etl-input-div ul>li').draggable('disable');
                        $('#etl-transform-div ul>li').draggable('disable');
                    }
                    $("#etl-bottom-content").append(self.get_node(id));
                    $("#etl-bottom-content").css({'position':'relative'});

                    if (self.currentTransformation.state == 'saved') {
                        self.currentTransformation.state = 'changed';
                    }
                    ;
                    self.load_state();
                    self.bindeo_nodos();
                    $('#id_' + id + '-' + copy).position({
                        of:$('body'),
                        my:'center center',
                        at:'left top',
                        offset:ev.pageX + ' ' + ev.pageY,
                        using:using
                    });
                    self.connector_jsPlumb(self.currentTransformation.currentjsPlumbObj);
                    self.disabled_enabled_buttons();
                },
                tolerance:'fit'
            });
        },

        /*
        Create a node
        @param node: node identifier.
        @return: node html.
        * */
        get_node:function (node) {
            var param = this.edit_attr_name(node);
            /*Nodos destino*/
            if (param == 'sql_target') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label class="label_etl_nodes">SQL Target</label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center; display: inline-block; margin-top: 6px;"></div></div>';
            }
            if (param == 'csv_target') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label class="label_etl_nodes">CSV Target</label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center; display: inline-block; margin-top: 6px;"></div></div>';
            }
            if (param == 'cache') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:62px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Cache</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            /*Nodos origen*/
            if (param == 'sql_source') {
                var div = '<div class="w" name="' + node + '" id="id_' + param + '-' + copy + '" style="float: left; border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes">SQL Source</label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0" >Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'date_generator') {
                var div = '<div class="w" name="' + node + '" id="id_' + param + '-' + copy + '" style="float: left; border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes">Date Generator</label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0" >Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'csv_source') {
                var div = '<div class="w" name="' + node + '" id="id_' + param + '-' + copy + '" style="float: left; border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes">CSV Source</label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0" >Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'start') {
                var div = '<div class="w" name="' + node + '" id="id_' + param + '-' + copy + '" style="float: left; border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:63px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Start</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0" >Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            /*Nodos pasos*/
            if (param == 'fil') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Filter Row</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0">Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'derive') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:62px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Derive</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0">Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'select') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:76px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Select Value</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0">Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'transf') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:63px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Transf</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0">Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            if (param == 'job') {
                var div = '<div class="w t" name="' + node + '" id="id_' + param + '-' + copy + '" style="border-color:black; border: 1px solid #dbd7d7; border-radius: 5px 5px 5px 5px; width:45px; height:63px; padding-left:2px; padding-top:2px; padding-right:2px; padding-bottom:2px">';
                div += '<label id = ' + param + ' class="label_etl_nodes"><span>Job</span></label><div id="etl-' + param + '-div">';
                div += '</div>';
                div += '<a class="ep ui-icon ui-icon-arrowthick-1-e" style="margin:-10px -2px 0 0">Connect</a>';
                div += '<div id="label_' + param + '_' + copy + '" style="clear:both; text-align: center;"></div></div>';
            }
            return div;
        },
        /****************************End function to construct a drop node********************/

        /*
        Close zoom
        * */
        close_zoom:function () {
            $("#preview-zoom-screen").hide();
            $("#etl-container").show('slow');
            $("#preview-zoom").html('');
            $("#preview-zoom").removeData();
        },

        /*
        Append table with preview values to a dialog
        @param attr_name: name of the JS element.
        @param dialog: dialog to display de table.
        @param connect: conncections.
        @param final_value: rows to preview.
        * */
        append_preview_table:function (attr_name, dialog, connect, final_value) {
            var date = new Date();
            var self = this;
            $.when(new openerp.web.Model(self.model + ".transformation").get_func("preview_sql_source")(connect, final_value).pipe(function (result) {
                if(result['error']){
                    $("#etl-bottom-content-info").append("<span style='color:red;'>" + date.toDateString() + " " + result['error'] + "</span><br>");
                    self.exportData();
                }else{
                    try{
                        if (self.ptable != null) {
                            self.ptable.fnDestroy("true");
                            self.ptable = null;
                        }
                        dialog.open();
                        $('#preview-zoom-screen').show().appendTo(dialog.$element);
                        $('#preview-zoom').html('<table cellpadding="0" cellspacing="0" border="1" class="display" id="datatable-'+attr_name+'"></table>');

                        $(result['headers']).appendTo('#preview-zoom');
                        self.ptable = $('#datatable-'+attr_name).dataTable({

                            "sScrollY": "250px",
							"sScrollX": "100%",
							"bSortClasses": false,
							"bProcessing": true,
					        "aaData": result['aaData'],
					        "aoColumns":result['aoColumns'],
					        "sDom": "frtiS",
					        "bDeferRender": true,
                            "oLanguage":{

                                "sLengthMenu":_t("Display _MENU_ records per page"),
                                "sZeroRecords":_t("Nothing found - sorry"),
                                "sInfo":_t("Showing _START_ to _END_ of _TOTAL_ records"),
                                "sInfoEmpty":_t("Showing 0 to 0 of 0 records"),
                                "sInfoFiltered":_t("(filtered from _MAX_ total records)"),
                                'sSearch':_t("Search"),
                            
                                'oPaginate':{

                                    'sFirst':_t("First"),
                                    'sPrevious':_t("Previous"),
                                    'sNext':_t("Next"),
                                    'sLast':_t("Last")
                                }
                            }

                        });
                        $("#etl-bottom-content-info").html("");
                        $("#etl-save-log-div").attr('title', _t('No log to save'));
                        $("#etl-log-palette > a").removeAttr('href');
                    }
                 catch(e){
                     dialog.close();
                     $("#etl-bottom-content-info").append("<span style='color:red;'>" + date.toDateString() + " " + e.message + "</span><br>");
                 }
                };
            }));
        },

        /*
        Preview stream
        * */
        preview_dialog:function () {
            var self = this;
            var date = new Date();
            var selector = $(".node_selected");
            var attr_name = selector.attr("name");
            var attr_id = selector.attr("id");
            if (attr_name) {
                if (attr_name.split("-").length > 1) {

                    if (!self.is_output_node(attr_id)) {
                        $('#oe_loading').show();
                        var current_rel = self.get_node_selected_conn(attr_id);
                        var dialog = new openerp.web.Dialog(this, {
                            title:_t('Preview'),
                            width:800,
                            resizable:false,
                            buttons:[
                                {text:_t("OK"), click:function () {
                                    $(this).dialog('destroy');
                                }}
                            ]
                        });
                        if(current_rel)
                            self.append_preview_table(attr_name, dialog, current_rel);
                        else
                            self.append_preview_table(attr_name, dialog, attr_name);
                        
                    } else {
                        $("#etl-bottom-content-info").append("<span style='color: #ff0000;'>" + date.toDateString() + " Can't make preview in an output node !</span><br>");
                        self.exportData();
                    }
                } else {
                    $("#etl-bottom-content-info").append("<span style='color: #ff0000;'>" + date.toDateString() + " No datas to preview in node " + attr_id + "</span><br>");
                    self.exportData();
                }
            }else{
                $("#etl-bottom-content-info").append("<span style='color: #ff0000;'>" + date.toDateString() + " No node selected !</span><br>");
                self.exportData();
            };
        },

        /*
        Clear workspace, set the transformation object new
        * */
        clear_workspace:function () {
            var self = this;
            $('#oe_loading').show();
            $("#etl-bottom-content").empty();
            $("#etl-bottom-content-info").empty();
            self.currentTransformation = new Transformation();
            self.load_state();
            self.disabled_enabled_buttons();
            copy = copy + 3;
            self.clear_jsPlumb();
            $('#etl-output-div ul>li').draggable('enable');
            $('#etl-input-div ul>li').draggable('enable');
            $('#etl-transform-div ul>li').draggable('enable');
            $('#etl-jobs-div ul>li').draggable('enable');
        },

        /*
        Remove class node_selected from all elements
        * */
        remove_class_selected:function () {
            $("#etl-bottom-content").children().each(function () {
                $(this).removeClass('node_selected');
            });
        },

//--------- Functions to open nodes form ----------------//
        /*
        Open CSVSourceNode form
        @param js_id: JS element id.
        * */
        get_view_form_csv_source:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add CSV source node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var label = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_csv_source_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'csv_source-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.csv.source',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
        Open DeriveNode form
        @param js_id: JS element id.
        * */
        get_view_form_derive:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Derive node'),
                width:800,
                destroy_on_close:true,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_derive_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'derive-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });
                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.derive',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open FilterRowNode form
         @param js_id: JS element id.
         * */
        get_view_form_filter:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Filter node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_fil_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'fil-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });
                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.filter.row',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open DateGeneratorNode form
         @param js_id: JS element id.
         * */
        get_view_form_date_generator:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Date generator node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_date_generator_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'date_generator-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-').length > 1) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.date.generator',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open SQLSourceNode form
         @param js_id: JS element id.
         * */
        get_view_form_sql_source:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add SQL source node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_sql_source_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'sql_source-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.source',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open SQLTargetNode form
         @param js_id: JS element id.
         * */
        get_view_form_sql_target:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add SQL target node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_sql_target_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'sql_target-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.target',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open ClearCacheNode form
         @param js_id: JS element id.
         * */
        get_view_form_clear_cache:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Clear cache node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_cache_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'cache-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.clear.cache',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open FunctionSelectNode form
         @param js_id: JS element id.
         * */
        get_view_form_select_value:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Select value node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_select_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'select-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.select.value',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open CSVTargetNode form
         @param js_id: JS element id.
         * */
        get_view_form_csv_target:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add CSV target node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_csv_target_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'csv_target-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.csv.target',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open Save Transformation as form
         @param action: action.
         * */
        get_view_form_save_as_job:function (action) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Save job'),
                width:500,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            self.do_action(action);
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            if (self.validadate_fields($(this).children().attr("id"))) {
                                var form_view = action_manager.inner_viewmanager.views.form.controller;
                                self.currentTransformation.relations = self.get_relations();
                                self.currentTransformation.connections = self.get_nodes_connections(self.currentTransformation.relations);//self.get_paths();//
                                self.currentTransformation.name = form_view.get_fields_values().name;
                                self.currentTransformation.description = form_view.get_fields_values().description;
                                self.currentTransformation.body = $("#etl-bottom-content").html();
                                self.save_job().then(function(){
                                    self.disabled_enabled_buttons();
                                });
                                self.currentTransformation.state = 'saved';
                                self.disabled_enabled_buttons();
                                self.do_action(action);
                                $(this).dialog('destroy');
                            }
                            else {
                                self.show_error_message($(this).children().attr("id"));
                            }
                        }
                    }
                ]
            }).open();
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.jobs',
                res_id:self.process_id,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false,
                    designer : true
                }
            });
        },

        /*
         Open form view ir_cron adapted in df_bi_etl_tool module
         @param js_id: JS element id.
         @param view_id: view id created in module df_bi_etl_tool.
         * */
        get_view_form_start_job:function (js_id, view_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Start node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var pri = form_view.get_fields_values().priority;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_start_" + id_nombre).html(self.edit_label_name(name));

                                self.currentTransformation.cron_id = id;
                                if (id) {
                                    $('#' + js_id).attr('name', 'start-' + id);
                                }
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    if (self.valid_priority(form_view.get_fields_values().priority)) {
                                        dialog.close();
                                    } else {
                                        self.priority_error_message();
                                    }
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'ir.cron',
                res_id:idact,
                views:[
                    [view_id, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
        Open Job form
        @param js_id: JS element id.
        * */
        get_view_form_node_job:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Job node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_job_" + id_nombre).html(self.edit_label_name(name));

                                $('#' + js_id).attr('name', 'job-' + id);
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.node.job',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open Transformation form
         @param js_id: JS element id.
         * */
        get_view_form_node_transf:function (js_id) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Add Transformation node'),
                width:800,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),
                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;

                            form_view.do_save(function () {
                                id = form_view.get_selected_ids()[0];

                                var name = form_view.get_fields_values().name;
                                var id_nombre = js_id.split("-")[1];
                                $("#label_transf_" + id_nombre).html(self.edit_label_name(name));
                                if (id) {
                                    $('#' + js_id).attr('name', 'transf-' + id);
                                }
                            }).then(function () {
                                    if(self.currentTransformation.state == 'saved')
                                        self.save_transf_data();
                                    dialog.close();
                                });

                        }
                    }
                ]
            }).open();
            self.remove_class_selected();
            if ($('#' + js_id).attr('name').split('-')) {
                idact = parseInt($('#' + js_id).attr('name').split('-')[1]);
            } else {
                idact = self.process_id;
            }
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.node.transf',
                res_id:idact,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open Save Transformation as form
         @param action: action to perform.
         * */
        get_view_form_save_as_transform:function (action) {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Save transformation'),
                width:500,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            self.do_action(action);
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),

                        click:function () {
                            if (self.validadate_fields($(this).children().attr("id"))) {
                                var form_view = action_manager.inner_viewmanager.views.form.controller;
                                self.currentTransformation.relations = self.get_relations();
                                self.currentTransformation.connections = self.get_nodes_connections(self.currentTransformation.relations);//self.get_paths();//
                                self.currentTransformation.name = form_view.get_fields_values().name;
                                self.currentTransformation.description = form_view.get_fields_values().description;
                                self.save_transformation().then(function(){
                                    self.disabled_enabled_buttons();
                                });
                                self.currentTransformation.state = 'saved';
                                self.disabled_enabled_buttons();
                                $(this).dialog('destroy');
                                self.do_action(action);
                            } else {
                                self.show_error_message($(this).children().attr("id"));
                            }
                        }
                    }
                ]
            }).open();
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.transformation',
                res_id:self.process_id,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false,
                    designer : true
                }
            });
        },

        /*
         Open Edit Transformation form
         * */
        get_view_form_edit_transform:function () {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Edit transformation'),
                width:500,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),

                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;
                            self.currentTransformation.name = form_view.get_fields_values().name;
                            self.currentTransformation.description = form_view.get_fields_values().description;
                            self.save_transf_data().then(function(){
                                self.disabled_enabled_buttons();
                            });
                            self.currentTransformation.state = 'saved';
                            self.disabled_enabled_buttons();
                            $(this).dialog('destroy');
                        }
                    }
                ]
            }).open();
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.transformation',
                res_id:self.currentTransformation.id,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
         Open Edit Job form
         * */
        get_view_form_edit_job:function () {
            var self = this;
            var action_manager = new openerp.web.ActionManager(this);
            var dialog = new openerp.web.Dialog(this, {
                title:_t('Edit Job'),
                width:500,
                buttons:[
                    {
                        text:_t("Cancel"),
                        click:function () {
                            $(this).dialog('destroy');
                        }
                    },
                    {
                        text:_t("Save"),

                        click:function () {
                            var form_view = action_manager.inner_viewmanager.views.form.controller;
                            self.currentTransformation.name = form_view.get_fields_values().name;
                            self.currentTransformation.description = form_view.get_fields_values().description;
                            self.currentTransformation.state = 'saved';
                            self.save_job_datas().then(function(){
                                self.disabled_enabled_buttons();
                            });
                            self.disabled_enabled_buttons();
                            $(this).dialog('destroy');
                        }
                    }
                ]
            }).open();
            action_manager.appendTo(dialog.$element);
            action_manager.do_action({
                res_model:'df.bi.etl.tool.jobs',
                res_id:self.currentTransformation.id,
                views:[
                    [false, 'form']
                ],
                type:'ir.actions.act_window',
                flags:{
                    search_view:false,
                    sidebar:false,
                    views_switcher:false,
                    action_buttons:false,
                    pager:false,
                    display_title:false
                }
            });
        },

        /*
        Save Job or Transformation
        @param type: job or transformation
        @param action: action to perform.
        * */
        main_save:function (type, action) {
            self = this;
            switch (type) {
                case 'transformation':
                    self.save_transform(action);
                    break;
                case 'job':
                    self.main_save_job(action);
                    break;
            }
        },

        /*
        Save Transformation
        @param action: action to perform.
        * */
        save_transform:function (action) {
            var Myself = this;
            switch (Myself.currentTransformation.state) {
                case 'new':
                    Myself.get_view_form_save_as_transform(action);
                    break;
                case 'changed':
                    Myself.save_transf_data().then(function(){
                        Myself.do_action(action);
                    });
                    break;
            }
        },

        /*
        Open save as job form or just save job
        @param action: action to perform.
        * */
        main_save_job:function (action) {
            self = this;
            switch (this.currentTransformation.state) {
                case 'new':
                    self.get_view_form_save_as_job(action);
                    break;
                case 'changed':
                    self.save_job_datas();
                    self.do_action(action);
                    break;
            }
        },

        /*
        Save Job values into database
        * */
        save_job_datas:function () {
            var self = this;
            self.update_transformation_values();
            self.currentTransformation.state = 'saved';
            vals = self.currentTransformation.get_transf_data();
            vals['cron_id'] = self.currentTransformation.cron_id;
            return $.when(new openerp.web.Model(this.model + ".jobs").get_func("write_job")(self.currentTransformation.id, vals).pipe(function (result) {
                self.disabled_enabled_buttons();
            }).then(function(){
                    self.load_state();
                }));
        },

        /*
        Get current values in designer.
        * */
        update_transformation_values:function () {
            var self = this;
            self.currentTransformation.nodos = self.get_nodes_and_positions();
            self.currentTransformation.relations = self.get_relations();
            self.currentTransformation.connections = self.get_nodes_connections(self.currentTransformation.relations);
        },

        /*
        Save transformation values into database
        * */
        save_transf_data:function () {
            var self = this;
            self.update_transformation_values();
            self.currentTransformation.state = 'saved';
            vals = self.currentTransformation.get_transf_data();
            return $.when(new openerp.web.Model(this.model + ".transformation").get_func("write_tran")(self.currentTransformation.id, vals).pipe(function (result) {
                self.disabled_enabled_buttons();
            }).then(function(){
                    self.load_state();
                }));
        },

        /*
        Execute a function
        @param action: function to execute.
        * */
        do_action:function (action) {
            var self = this;
            switch (action) {
                case 'execute':
                    self.execute_brewery_transformation(self.currentTransformation.id);
                    break;
                case 'open_transf':
                    self._search_create_popup_transformation("search");
                    break;
                case 'open_job':
                    self._search_create_popup_job("search");
                    break;
                case 'new':
                    self.clear_workspace();
                    break;
            }
        },

//----------------- Bind model functions -----------------//

        /*
        Execute transformation
        @param param: transformation id.
        * */
        execute_brewery_transformation:function (param) {
            var self = this;
            return new openerp.web.Model("df.bi.etl.tool.transformation").get_func("main_execute")([param]).pipe(function (result) {

                self.log_info(self.currentTransformation.name);

                if (result == true || result == null) {
                    $("#etl-bottom-content").children().each(function () {
                        $(this).removeClass('node_error');
                    });
                } else {
                    node = result.toString();
                    $("#etl-bottom-content").children().each(function () {
                        $(this).removeClass('node_error');
                    });
                    $("#etl-bottom-content").children().each(function () {
                        if ($(this).attr('name') == node) {
                            $(this).addClass('node_error');
                            return
                        }
                    });
                }
            }).then(function(){
                });
        },

        /*
        Display the transformation logs
        @param name: transformation name.
        * */
        log_info:function (name) {
            var self = this;
            $('#etl-bottom-content-info').html("");
            return new openerp.web.Model("df.bi.etl.tool.transformation").get_func("read_log_file")(name).pipe(function (result) {
                $('#etl-bottom-content-info').append(result);
            });
        },

        /*
        Save transformation datas into database
        * */
        save_transformation:function () {
            var self = this;
            self.currentTransformation.nodos = self.get_nodes_and_positions();
            self.vals = self.currentTransformation.get_transf_data();
            return new openerp.web.Model("df.bi.etl.tool.transformation").get_func("save_transformation")(self.vals).pipe(function (result) {
                self.currentTransformation.id = result;
                self.currentTransformation.state = 'saved';
            });
        },

        /*
        Save job datas into database
        * */
        save_job:function () {
            var self = this;
            var id_cron = self.currentTransformation.cron_id;
            self.currentTransformation.nodos = self.get_nodes_and_positions();
            self.currentTransformation.state = 'saved';
            vals = self.currentTransformation.get_transf_data();
            vals['cron_id'] = id_cron;
            return new openerp.web.Model("df.bi.etl.tool.jobs").get_func("save_job")(vals).pipe(function (result) {
                self.currentTransformation.id = result;
            });
            self.disabled_enabled_buttons();
        },

        /*
        Get the transformation info to open it
        @param id: transformation id.
        * */
        open_transf:function (id) {
            var self = this;
            new openerp.web.Model("df.bi.etl.tool.transformation").get_func("load_transformation")(id).pipe(function (result) {
                if (result) {
                    self.currentTransformation.load_attrs(result);
                    var openInstance = self.getjsplumbInstance();
                    self.load_state();
                    self.disabled_enabled_buttons();
                    if (self.currentTransformation.nodos.length > 2) {
                        var nodos = self.currentTransformation.nodos;
                        nodos = nodos.split("[")[1];
                        nodos = nodos.split("]")[0];
                        var lista_nodos = nodos.split(",");
                        for (var int = 0; int < lista_nodos.length; int++) {
                            var nodo = lista_nodos[int].split("'")[1];
                            nodo = nodo.split("'")[0];
                            var nodo_name = nodo.split("+")[0];
                            var nodo_id_name = int + 1;
                            if (nodo_name.split("-")[1]) {
                                nodo_id_name = "-" + nodo_name.split("-")[1];
                            }
                            var nodo_id = nodo.split("+")[1];
                            nodo_id = nodo_id.split("||")[0];
                            var nodo_position = nodo.split("||")[1];
                            var nodo_left = nodo_position.split("--")[0];
                            var nodo_top = nodo_position.split("--")[1];
                            nodo_left = nodo_left.split(":")[0];
                            nodo_top = nodo_top.split(":")[0];
                            var nodo_label = nodo.split(":")[1];
                            nodo_name = nodo_name.split("-")[0];
                            /*REVISAR ESTO PARA CARGAR NODOS LLENOS*/
                            $("#etl-bottom-content").append(self.get_node(nodo_name));
                            $('[name = "' + nodo_name + '"]').attr('id', '' + nodo_id + '');
                            $("#" + nodo_id).attr('name', '' + nodo_name + nodo_id_name + '');
                            $("#" + nodo_id).css('left', '' + nodo_left + '');
                            $("#" + nodo_id).css('top', '' + nodo_top + '');
                            $("#" + nodo_id).find("div[id^='label']").attr("id", 'label_' + nodo_name + '_' + nodo_id.split("-")[1] + '');
                            $("#" + nodo_id).find("div[id^='label']").html(self.edit_label_name(nodo_label));
                        }
                    }

                    if (self.currentTransformation.relations.length > 0) {
                        var relations = self.currentTransformation.relations;
                        for (var int2 = 0; int2 < relations.length; int2++) {
                            var nodoOrigen = relations[int2].split("|")[0];
                            var nodoDestino = relations[int2].split("|")[1];
                            try {
                                var e0 = openInstance.addEndpoint(nodoOrigen, {
                                    endpoint:"Blank",
                                    anchor:"Continuous"
                                });
                            }
                            catch (e) {
                                console.log(e.message);
                            }
                            var e1 = openInstance.addEndpoint(nodoDestino, {
                                endpoint:"Blank",
                                anchor:"Continuous"
                            });
                            try {
                                openInstance.connect({
                                    source:e0,
                                    target:e1,
                                    paintStyle:{
                                        lineWidth:2.5,
                                        strokeStyle:"#000"
                                    },
                                    container:$("#etl-bottom-content"),
                                    anchor:"Continuous",
                                    overlays:[
                                        ["PlainArrow", {
                                            location:1,
                                            width:10,
                                            length:6
                                        }]
                                    ],
                                    connector:["Straight"]
                                });
                            }
                            catch (err) {
                                console.log(err.message);
                            }
                        }
                    }

                    self.load_etl_events();
                    self.bindeo_nodos();
                    self.connector_jsPlumb(openInstance);
                    self.currentTransformation.currentjsPlumbObj = openInstance;
                    $('#etl-jobs-div ul>li').draggable('disable');
                    self.currentTransformation.state = 'saved';
                    self.load_state();
                    self.disabled_enabled_buttons();
                    $("#etl-save-log-div").attr('title', _t('No log to save'));
                    $("#etl-log-palette > a").removeAttr('href');
                }

            });

        },

        /*
         Get the job info to open it
         @param id: job id.
         * */
        open_job:function (id) {
            var self = this;
            new openerp.web.Model("df.bi.etl.tool.jobs").get_func("load_job")(id).pipe(function (result) {
                if (result) {
                    self.currentTransformation.load_attrs(result);
                    var openInstance = self.currentTransformation.currentjsPlumbObj;
                    self.load_state();
                    self.disabled_enabled_buttons();
                    if (self.currentTransformation.nodos.length > 2) {
                        var nodos = self.currentTransformation.nodos;
                        nodos = nodos.split("[")[1];
                        nodos = nodos.split("]")[0];
                        var lista_nodos = nodos.split(",");
                        for (var int = 0; int < lista_nodos.length; int++) {
                            var nodo = lista_nodos[int].split("'")[1];
                            nodo = nodo.split("'")[0];
                            var nodo_name = nodo.split("+")[0];
                            var nodo_id_name = int + 1;
                            if (nodo_name.split("-")[1]) {
                                nodo_id_name = "-" + nodo_name.split("-")[1];
                            }
                            var nodo_id = nodo.split("+")[1];
                            nodo_id = nodo_id.split("||")[0];
                            var nodo_position = nodo.split("||")[1];
                            var nodo_left = nodo_position.split("--")[0];
                            var nodo_top = nodo_position.split("--")[1];
                            nodo_left = nodo_left.split(":")[0];
                            nodo_top = nodo_top.split(":")[0];
                            var nodo_label = nodo.split(":")[1];
                            nodo_name = nodo_name.split("-")[0];
                            /*REVISAR ESTO PARA CARGAR NODOS LLENOS*/
                            $("#etl-bottom-content").append(self.get_node(nodo_name));
                            $('[name = "' + nodo_name + '"]').attr('id', '' + nodo_id + '');
                            $("#" + nodo_id).attr('name', '' + nodo_name + nodo_id_name + '');
                            $("#" + nodo_id).css('left', '' + nodo_left + '');
                            $("#" + nodo_id).css('top', '' + nodo_top + '');
                            $("#" + nodo_id).find("div[id^='label']").attr("id", 'label_' + nodo_name + '_' + nodo_id.split("-")[1] + '');
                            $("#" + nodo_id).find("div[id^='label']").html(nodo_label);
                        }
                    }

                    if (self.currentTransformation.relations.length > 0) {
                        var relations = self.currentTransformation.relations;
                        for (var int2 = 0; int2 < relations.length; int2++) {
                            var nodoOrigen = relations[int2].split("|")[0];
                            var nodoDestino = relations[int2].split("|")[1];
                            try {
                                var e0 = openInstance.addEndpoint(nodoOrigen, {
                                    endpoint:"Blank",
                                    anchor:"Continuous"
                                });
                            }
                            catch (e) {
                                console.log(e.message);
                            }
                            var e1 = openInstance.addEndpoint(nodoDestino, {
                                endpoint:"Blank",
                                anchor:"Continuous"
                            });
                            try {
                                openInstance.connect({
                                    source:e0,
                                    target:e1,
                                    paintStyle:{
                                        lineWidth:2.5,
                                        strokeStyle:"#000"
                                    },
                                    container:$("#etl-bottom-content"),
                                    anchor:"Continuous",
                                    overlays:[
                                        ["PlainArrow", {
                                            location:1,
                                            width:10,
                                            length:6
                                        }]
                                    ],
                                    connector:["Straight"]
                                });
                            }
                            catch (err) {
                                console.log(err.message);
                            }
                        }
                    }
                    self.load_etl_events();
                    self.bindeo_nodos();
                    self.connector_jsPlumb(openInstance);
                    self.currentTransformation.currentjsPlumbObj = openInstance;
                    $('#etl-output-div ul>li').draggable('disable');
                    $('#etl-input-div ul>li').draggable('disable');
                    $('#etl-transform-div ul>li').draggable('disable');
                    self.currentTransformation.state = 'saved';
                    self.load_state();
                    self.disabled_enabled_buttons();
                    $("#etl-save-log-div").attr('title', _t('No log to save'));
                    $("#etl-log-palette > a").removeAttr('href');
                }
            });
        },

        /*
        Get number of nodes node in workspace
        @param node: node id.
        * */
        get_div_counter:function (node) {
            var divs = [];
            $("#etl-bottom-content").children().each(function (index) {
                if (this.id.split('-')[0] == "id_" + node) {
                    divs.push(parseInt(this.id.split('-')[1]));
                }
            });
            if (divs.length > 0) {
                divs.sort(function (a, b) {
                    return a - b;
                });
                return divs.pop();
            }
            ;
            return 0;
        },

        /*
        Check if there are nodes in workspace
        @return: number of nodes.
        * */
        exist_nodes:function () {
            var divs = [];
            $("#etl-bottom-content").children().each(function (index) {
                if (this.id.indexOf('id_') != -1) {
                    divs.push(this.id);
                }
            });
            return divs.length > 0;
        },

        /*
        Get list of nodes id in workspace
        @return: node id list.
        * */
        get_nodes_list:function () {
            var divs = [];
            $("#etl-bottom-content").children().each(function (index) {
                if (this.id.split('_')[0] == "id") {
                    divs.push(this.id);
                }
            });
            return divs;
        },

        /*
        Get nodes connections info
        @param relations: relations between nodes.
        @return: connections list.
        * */
        get_nodes_connections:function (relations) {
            var connections = []
            for (var i = 0; i < relations.length; i++) {
                var splits = relations[i].split("|");
                var name_source_node = $("#" + splits[0]).attr("name");
                var name_target_node = $("#" + splits[1]).attr("name");

                if (name_source_node.split('-')[1] == 'undefined') {
                    name_source_node = name_source_node.split('-')[0];
                }

                if (name_target_node.split('-')[1] == 'undefined') {
                    name_target_node = name_target_node.split('-')[0];
                }

                var concat = name_source_node + "|" + name_target_node;
                connections.push(concat);
            }
            ;

            return connections;
        },

        /*
        Get nodes and position existing in workspace
        @return: list of nodes in workspace.
        * */
        get_nodes_and_positions:function () {
            var nodos = [];
            $("#etl-bottom-content").children().each(function (index) {
                var div_identificador_sql_source = new RegExp("id_sql_source-", "i");
                var div_identificador_date_generator = new RegExp("id_date_generator-", "i");
                var div_identificador_csv_source = new RegExp("id_csv_source-", "i");
                var div_identificador_cache = new RegExp("id_cache-", "i");
                var div_identificador_select_value = new RegExp("id_select-", "i");
                var div_identificador_filter = new RegExp("id_fil-", "i");
                var div_identificador_derive = new RegExp("id_derive-", "i");
                var div_identificador_sql_out = new RegExp("id_sql_target-", "i");
                var div_identificador_csv_out = new RegExp("id_csv_target-", "i");
                var div_identificador_div_start = new RegExp("id_start-", "i");
                var div_identificador_div_transf = new RegExp("id_transf-", "i");
                var div_identificador_div_end = new RegExp("id_job-", "i");
                var id = $(this).attr("id");
                var name = $(this).attr("name");
                var label = $(this).find("div[id^='label']").html();
                var left = $(this).css('left');
                var top = $(this).css('top');
                var name_id_pos = name + "+" + id + "||" + left + "--" + top + ":" + label;
                if (div_identificador_derive.test(id) == true || div_identificador_csv_source.test(id) == true || div_identificador_cache.test(id) == true || div_identificador_cache.test(id) == true || div_identificador_filter.test(id) == true || div_identificador_select_value.test(id) == true || div_identificador_sql_source.test(id) == true || div_identificador_date_generator.test(id) == true || div_identificador_sql_out.test(id) == true || div_identificador_csv_out.test(id) == true) {
                    nodos.push(name_id_pos);
                }
                if (div_identificador_div_start.test(id) == true || div_identificador_div_transf.test(id) == true || div_identificador_div_end.test(id) == true) {
                    nodos.push(name_id_pos);
                }
            })
            return nodos;
        },

        /*
        Get relations between nodes.
        @return: relations list.
        * */
        get_relations:function () {
            var self = this;
            var relations = [];
            self.currentTransformation.currentjsPlumbObj.select().each(function (connection) {
                var sourceID = connection.sourceId;
                var targetID = connection.targetId;
                relations.push(sourceID + "|" + targetID);
            });
            return relations;
        },

        /*
        Connections to the selected node
        @param id: node id.
        @return: connection list or False if error exists.
        * */
        get_node_selected_conn:function (id) {
            var self = this;
            var conn = self.get_relations();
            var rel = [];
            var flag = false;
            for (var i = 0; i < conn.length; i++) {
                var sourceID = conn[i].split('|')[0];
                var targetID = conn[i].split('|')[1];
                if (flag) {
                    if (last != sourceID) {
                        rel.pop();
                        flag = false;
                    }
                }
                if (sourceID == id) {
                    return $("#" + id).attr('name');
                } else if (targetID == id) {
                    rel.push(sourceID + "|" + targetID);
                    return self.get_nodes_connections(rel);
                } else {
                    rel.push(sourceID + "|" + targetID);
                    var last = targetID;
                    flag = true;
                }
            }
            return false;
        },

        /*
        Check if is an output node
        @param id: node id.
        * */
        is_output_node:function (id) {
            var sp = id.split('-');

            return (sp[0] == 'id_sql_target' || sp[0] == 'id_csv_target' || sp[0] == 'id_cache');

        },

        /*
        Remove all connections for a node
        @param target_id: id for detach connections.
        * */
        remove_parent_connection:function (target_id) {
            var self = this;
            self.currentTransformation.currentjsPlumbObj.detachAllConnections(target_id);
        },

        /*
        Validate priority(between 1 and 10)
        @param p: priority
        @return: true or false;
        * */
        valid_priority:function (p) {
            var b = true;
            if (p < 0 || p > 10) {
                b = false;
            }
            return b;
        },
//----------- Bind etl designer events --------------//

        /*
        Load all etl designer events
        * */
        load_etl_events:function () {
            var self = this;
            $(document).unbind('keydown');
            $(document).unbind('keyup');
            $(document).keypress(function (e) {
                if (e.keyCode == 46) {
                    var node_selected = $('.node_selected');
                    if (node_selected.attr("id")) {
                        $("#dialog-confirm").dialog({
                            resizable:false,
                            height:180,
                            modal:true,
                            buttons:[
                                {text:_t("Yes"), click:function () {
                                    if (self.currentTransformation.state != 'new') {
                                        self.currentTransformation.state = 'changed';
                                        self.load_state();
                                        self.disabled_enabled_buttons();
                                    }
                                    self.delete_node(node_selected);
                                    if (!self.exist_nodes()) {
                                        if(self.currentTransformation.id){
                                            $.when(new openerp.web.Model('df.bi.etl.tool.transformation').get_func("delete_transformation")(self.currentTransformation.id).pipe(function (result) {
                                            }));
                                        }
                                        self.clear_workspace();
                                    }
                                    $(this).dialog('close');
                                }},
                                {text:_t("No"), click:function () {
                                    $(this).dialog('destroy');
                                }}
                            ]
                        });
                    }
                    return false;
                }
            });

            $("#etl-log-palette > a").click(function(){
                var data = self.get_logs();
                if(data){
                    $("#etl-log-palette > a").attr('href', 'data:text/log;base64,' + window.btoa(data));
                    $("#etl-log-palette > a > #etl-save-log-div").attr('title', 'Ready to save log file');
                }else{
                    $("#etl-bottom-content-info").html("No log to save");
                }
            });
            $("#etl-container").bind('contextmenu', function (evt) {
                evt.preventDefault();
            });
            $("#etl-clear-log-div").unbind("click");
            $("#etl-clear-log-div").click(function () {
                $('#oe_loading').show();
                $("#etl-bottom-content-info").empty();
                $("#etl-save-log-div").attr('title', _t('No log to save'));
                $("#etl-log-palette > a").removeAttr('href');
            });
        },

        /*
        Validate non empty fields
        @param fid: field id.
        @return: true if is OK, false if not.
        * */
        validadate_fields:function (fid) {
            flag = true;
            $("#" + fid + " td.required > input").each(function () {
                if ($(this).attr("value") == "") {
                    flag = false;
                }
            });
            return flag;
        },

        /*
        Get log from etl-bottom-content-info DIV
        @return: log details.
        * */
        get_logs:function () {
            var data = '';
            $("#etl-bottom-content-info > span").each(function () {
                data += $(this).text();
                data += '\r\n';
            });
            return data;
        },

        /*
        Set href to display dialog save file.
        * */
        exportData:function () {
            $("#etl-log-palette > a").attr('href', 'data:text/log;base64,' + window.btoa(this.get_logs()));
            $("#etl-log-palette > a > #etl-save-log-div").attr('title', 'Ready to save log file');
        },

        /*
        Display a notification error messages.
        * */
        show_error_message:function (fid) {
            var opts = {};
            if (fid) {
                opts.expires = true;
            }
            var container = $("#error-message").show().notify({speed:500,
                expires:1000});
            container.notify("create", {
            });
        },

        /*
        Display priority error notification
        * */
        priority_error_message:function () {
            var opts = {};
            opts.expires = true;
            var container = $("#error-message-p").show().notify({speed:500,
                expires:1000});
            container.notify("create", {
            });
        },

        /*
         Display do call error notification
         * */
        time_error_message:function () {
            var opts = {};
            opts.expires = true;
            var container = $("#error-message-t").show().notify({speed:500,
                expires:1000});
            container.notify("create", {
            });
        },

        /*
        Edit long transformation names
        @param name: transformation name.
        @return: transformation name formated.
        * */
        edit_label_name:function (name) {

            var newname = "";
            var pts = "...."

            if (name.length > 15) {
                for (var i = 0; i < 15; i++) {
                    newname += name[i];
                }
                return newname + pts;
            }
            return name;
        },

        /*
        Removing numbers from attr name
        @param param: attr name.
        @return: attr name formatted.
        * */
        edit_attr_name: function(param){
            var attr_name = "";
            if(param.indexOf('-') == -1){
                for(var i=0; i<param.length; i++){
                    if(isNaN(param[i])){
                        attr_name += param[i];
                    }
                }
                return attr_name;
            }
            return param;
        },

//------------ Delete elements -------------//

        /*
        Delete element from workspace
        @param node_selected: jquery selector.
        * */
        delete_node:function (node_selected) {
            var self = this;
            var n = node_selected.attr("id");
            self.remove_parent_connection(n);
            node_selected.remove();
        },

//-------------- jsPlumb Configurations ----------------//

        /*
        Load jsPlumb configurations
        @param obj: jsPlumb instance.
        * */
        connector_jsPlumb:function (obj) {
            var self = this;
            var curColourIndex = 1, maxColourIndex = 24, nextColour = function () {
                var R, G, B;
                R = parseInt(128 + Math.sin((curColourIndex * 3 + 0) * 1.3) * 128);
                G = parseInt(128 + Math.sin((curColourIndex * 3 + 1) * 1.3) * 128);
                B = parseInt(128 + Math.sin((curColourIndex * 3 + 2) * 1.3) * 128);
                curColourIndex = curColourIndex + 1;
                if (curColourIndex > maxColourIndex)
                    curColourIndex = 1;
                return "rgb(" + 0 + "," + 0 + "," + 0 + ")";
            };
            // initialise draggable elements.  note: jsPlumb does not do this by default from version 1.3.4 onwards.
            obj.draggable(obj.getSelector(".w"), {
                containment:'parent',
                start:function () {
                    if (self.currentTransformation.state == 'saved') {
                        self.currentTransformation.state = 'changed';
                        self.load_state();
                        self.disabled_enabled_buttons();
                    }
                }
            });
            obj.unbind("connection");
            obj.bind("connection", function (info, originalEvent) {
                if (self.currentTransformation.state != 'new') {
                    self.currentTransformation.state = 'changed';
                    self.load_state();
                    self.disabled_enabled_buttons();
                }
            });
            obj.unbind("beforeDrop");
            obj.bind("beforeDrop", function (conn) {
                if (self.get_relations().toString().indexOf(conn.sourceId + "|" + conn.targetId) == -1) {
                    return true;
                }
                else {
                    return false;
                }
            });
            // bind a click listener to each connection; the connection is deleted.
            //jsPlumb.unbind("click");
            obj.bind("click", function (connection) {
                obj.detach(connection);
                if (self.currentTransformation.state == 'saved') {
                    self.currentTransformation.state = 'changed';
                }
                self.load_state();
                self.disabled_enabled_buttons();
            });
            obj.unbind("contextmenu");
            obj.bind("contextmenu", function (component, originalEvent) {
                originalEvent.preventDefault();
                return false;
            });
            this.initEndpoints(nextColour, obj);
            obj.makeTarget(obj.getSelector(".w.t"), {

                dropOptions:{
                    hoverClass:"node_selected"
                },
                anchor:"Continuous",
                maxConnections:-1
            });

            obj.bind("onunload", function () {
                $(".w").remove();
            });
        },

        /*
        Clear jsPlumb instance
        * */
        clear_jsPlumb:function () {
            var self = this;
            $("#etl-bottom-content").removeData();
            self.currentTransformation.currentjsPlumbObj.reset();
        },

        /*
        Create a new jsPlumb instance
        @return: jsPlumb instance.
        * */
        getjsplumbInstance: function(){
            return jsPlumb.getInstance({
                Endpoint:["Blank"],
                tooltip:"Click to delete connection",
                HoverPaintStyle:{
                    strokeStyle:"red",
                    lineWidth:2.5
                },
                ConnectionOverlays:[
                    ["PlainArrow", {
                        location:1,
                        width:10,
                        length:6
                    }],
                    [ "Label", {
                        location:0.5,
                        id:"label",
                        cssClass:"aLabel ui-icon ui-icon-trash"
                    }]
                ]
            });
        },

        /*
        Load end point configutations.
        @param nextColor: color.
        @obj obj: jsPlumb instance.
        * */
        initEndpoints:function (nextColour, obj) {
            $(".ep").each(function (i, e) {
                var p = $(e).parent();
                obj.makeSource($(e), {
                    parent:p,
                    anchor:"Continuous",
                    connector:["Straight"],
                    connectorStyle:{
                        strokeStyle:nextColour(),
                        lineWidth:2.5
                    },
                    maxConnections:-1
                });
            });
        },

//------------- Notification popup --------------//
        /*
        Display a popup if a transformation is unsaved
        @param action: action to perform.
        @param type: transformation or job.
        @param name: transformation/job name.
        * */
        question_popup:function (action, type, name) {
            var self = this;
            switch (type) {
                case 'transformation':
                    title = _lt('Save transformation');
                    break;
                case 'job':
                    title = _lt('Save job');
                    break;
                default:
                    title = _lt('UnSaved Dialog');
                    break;
            }
            var text_tr = _lt('Note:</b> The changes will be lost.</p>')
            var img = '<img id="question" src="/df_bi_dashboard_designer/static/src/img/confirm.png"/>'
            var text = '<div id="text"><p>' + title + ' <b id="' + type + '_name">"' + name +
                '"</b></p>' + '<p><b id="note">' + text_tr + '</div>';
            var body = '<div class="dialog_question">' + img + text + '</div>';

            var dialog = new openerp.web.Dialog(this, {
                width:'35%',
                title:title,
                buttons:[
                    {text:_t("Yes"), click:function () {
                        $(this).dialog('destroy');
                        self.main_save(type, action);
                    }},

                    {text:_t("No"), click:function () {
                        $(this).dialog('destroy');
                        self.do_action(action);
                    }},
                    {text:_t("Cancel"), click:function () {
                        $(this).dialog('destroy');
                    }}
                ]
            }).open();
            dialog.$element.append(body);
        },
    });
};