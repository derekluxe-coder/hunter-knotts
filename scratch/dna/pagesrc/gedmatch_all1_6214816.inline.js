document.body.innerHTML=''
/*---*/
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
 calling_site = 'app'
/*---*/

    function validateForm() {
        var z = document.forms["MainForm"]["id_family"].value;
        if(/\D/.test(z)){
            alert("Your GEDCOM Number (which is NOT your dna kit) containes only digits (0-9)")
            return false;
        }
        return true;
    }
    
/*---*/

    // Tool Tracker API Functionality
    function TrackToolUsage(tool_name, user_payload) {
        var time = "2026-09-20 15:12:42";
        var user_ID = 1801729;
        var tool_tracker_api_payload = {
            user_id: user_ID,
            tool_name: tool_name,
            calling_site: calling_site,
            user_payload: JSON.stringify(user_payload),
            time: time
        };

        var tool_tracker_controller_payload = {
            tool_tracker_api_payload: JSON.stringify(tool_tracker_api_payload)
        }

        $.post("Include/ToolTracker.php", tool_tracker_controller_payload)
            .done(function(response) {
                console.log("Success");
            })
            .fail(function(jqXHR, textStatus, errorThrown) {
                console.error("Failed");
            });

        return;
    }

    $("input[value='Compare']").on("click", function() {
        var id_family = $("input[name='id_family']").val();
        var threshold_individual_name = $("select[name='nt']").val();
        var threshold_place_name = $("select[name='pt']").val();
        var threshold_date_match = $("select[name='dt']").val();
        var date_start = $("select[name='date_start']").val();
        var user_payload = {
            "id_family": id_family, 
            "threshold_individual": threshold_individual_name,
            "threshold_place": threshold_place_name,
            "threshold_date": threshold_date_match,
            "date_start": date_start
        };
        TrackToolUsage('gedcom_to_all', user_payload);
    });

/*---*/
function OptanonWrapper(){window.dataLayer.push({event:"OneTrustGroupsUpdated"})};