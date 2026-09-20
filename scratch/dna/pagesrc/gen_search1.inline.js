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

window.onload = function() {
    var initialValue = document.getElementById('primary_ged_search_id').value;
    showGedcomName(initialValue);
};

/*---*/

function showGedcomName(str) {
    if (!str) {
        document.getElementById("GedcomName").innerHTML = "All Family Trees (GEDCOMs)";
        document.getElementById('primary_ged_search_id').value = "";
        return;
    } else {
	var colon_posn = str.indexOf(":");
	var id_family, id_ged;
	if (colon_posn == -1){
	    id_family = str;
	    id_ged = "";
	} else {
	    id_family = str.substr(0, colon_posn).trim();
	    id_ged = str.substr(colon_posn+1).trim();
        }	
        var xmlhttp = new XMLHttpRequest();
        xmlhttp.onreadystatechange = function() {
            if (this.readyState == 4 && this.status == 200) {
		var response = this.responseText;
		var bar_posn = response.indexOf("|");
		if (bar_posn > 0){ // have a ged_id provided 
		  if (response.substr(0,1) == "?") { //invalid GED_id
		    alert("Individual " + id_ged + " not found.");
		    document.getElementById('primary_ged_search_id').value = id_family;
		    document.getElementById("GedcomName").innerHTML = response.substr(bar_posn+1);
		  } else {
		  // post to individual detail
                    const form = document.createElement('form');
                    form.method = 'post';
                    form.action = '/GEDCOM/individual_detail.php';
                    const id_family_field  = document.createElement('input');
                    id_family_field.type = 'hidden';
		    id_family_field.name = 'id_family';
		    id_family_field.value = id_family;
		    form.appendChild(id_family_field);
                    const id_ged_field  = document.createElement('input');
                    id_ged_field.type = 'hidden';
		    id_ged_field.name = 'id_ged';
		    id_ged_field.value = id_ged;
		    form.appendChild(id_ged_field);
                    document.body.appendChild(form);
		    alert("Going to individual " + str + ".");
                    form.submit();
		  }
	        } else {
                   document.getElementById("GedcomName").innerHTML = this.responseText;
                   if (this.responseText == "All Family Trees (GEDCOMs)"){
                     document.getElementById('primary_ged_search_id').value = "";
		     alert("Invalid GEDCOM key entered.");
		   }
                }
            }
        };
	// conver to POST some time
        xmlhttp.open("GET", "/Include/GedcomNameAPI.php?id_family=" + id_family + (colon_posn == -1? "" : "&id_ged=" + id_ged) , true);
        xmlhttp.send();
    }
}

/*---*/
function OptanonWrapper(){window.dataLayer.push({event:"OneTrustGroupsUpdated"})};