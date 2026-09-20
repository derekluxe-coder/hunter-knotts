      document.addEventListener('DOMContentLoaded', function() {(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-KJ83FTS')});

/*---*/

    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
    'userid': '1801729', //Current User ID
    'email': 'derekluxe@gmail.com', //email address of current user
    'plan_ID': '2', //plan ID of current user (free, Tier 1 monthly, Tier 1 automatic, etc)
    'creation_date': '2025-04-29T20:34:07.001Z', //date current user joined
    'tier1 end': '2026-10-18 00:00:00' //end date of Tier 1 membership
    });

/*---*/

					function updateStartEnd(select){
  						document.getElementById('opt_start').value = "";
  						document.getElementById('opt_end').value = "";

  						if(select.value == "0"){ //
    							document.getElementById('opt_start').disabled = true;
    							//document.getElementById('optStartTxt').style = 'color:gray';
    							document.getElementById('opt_end').disabled = true;
    							//document.getElementById('optEndTxt').style = 'color:gray';
  						}
  						else { // enable Start and End
    							document.getElementById('opt_start').disabled = false;
    							//document.getElementById('optStartTxt').style = 'color:black';
    							document.getElementById('opt_end').disabled = false;
    							//document.getElementById('optEndTxt').style = 'color:black';
	  					}
					}

					function updateStartEndOnFocus(select){

  						if(select.value == "0"){ //
    							document.getElementById('opt_start').value = "";
    							document.getElementById('opt_end').value = "";
    							document.getElementById('opt_start').disabled = true;
    							//document.getElementById('optStartTxt').style = 'color:gray';
    							document.getElementById('opt_end').disabled = true;
    							//document.getElementById('optEndTxt').style = 'color:gray';
  						}
  						else { // enable Start and End
    							document.getElementById('opt_start').disabled = false;
    							//document.getElementById('optStartTxt').style = 'color:black';
    							document.getElementById('opt_end').disabled = false;
    							//document.getElementById('optEndTxt').style = 'color:black';
  						}
					}
					
/*---*/
 foo = document.getElementById('chrz').value 
/*---*/
function OptanonWrapper(){window.dataLayer.push({event:"OneTrustGroupsUpdated"})};