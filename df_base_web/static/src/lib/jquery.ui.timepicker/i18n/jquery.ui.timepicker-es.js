/* Spanish initialisation for the jQuery time picker plugin. */
jQuery(function($){
    $.timepicker.regional['es'] = {
    			currentText: 'Ahora',
    			closeText: 'Aceptar',
    			timeOnlyTitle: 'Seleccione la Hora',
                timeText: 'Hora',
                hourText: 'Hora',
                minuteText: 'Minuto',   
			    secondText: 'Segundo',
		        millisecText: 'Milisegundo',
		        timezoneText: 'Zona Horaria',                
                amPmText: ['AM', 'PM'],
                closeButtonText: 'Aceptar',
                nowButtonText: 'Ahora',
                deselectButtonText: 'Deseleccionar' }
    $.timepicker.setDefaults($.timepicker.regional['es']);
});
