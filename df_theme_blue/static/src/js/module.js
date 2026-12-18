openerp.df_theme_blue = function(openerp) {
    function resize(){
        $('#oe_menu').css('width', $(window.top).width()-32);
    };
    function scrollModules(){
    	var speed = 25, scroll = 5, scrolling;
    
	    $('#menu_slider_left').mousedown(function() {
	        // scroll left
	        scrolling = window.setInterval(function() {
	            $('#oe_menu').scrollLeft( $('#oe_menu').scrollLeft() - scroll );
	        }, speed);
	    });
	    
	    $('#menu_slider_right').mousedown(function() {
	        // Scroll the element down
	        scrolling = window.setInterval(function() {
	            $('#oe_menu').scrollLeft( $('#oe_menu').scrollLeft() + scroll );
	        }, speed);
	    });
	    
	    $('#menu_slider_left, #menu_slider_right').bind({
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
    }
    openerp.web.Menu.include({
        on_loaded: function(data) {
            this._super(data);
            $(window).resize(resize);
            resize();
            scrollModules();
        }
    });
    
};