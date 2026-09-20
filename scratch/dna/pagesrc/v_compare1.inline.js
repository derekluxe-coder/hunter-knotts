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

  window.onpageshow = function () {
    window.scrollTo(0, 0);
  };

/*---*/

    $(document).ready(function () {
        UserKitSearch.init("kit1", "kit1-btn", "kit1-list");
    });

/*---*/

    $(document).ready(function () {
        UserKitSearch.init("kit2", "kit2-btn", "kit2-list");
    });

/*---*/

                                            function checkboxchanged(){
                                                resolution = document.getElementById('resolution')
                                                if (document.getElementById('checkbox').checked) {
                                                    resolution.value=0
                                                    resolution.enabled = false
                                                } else {
                                                    resolution.value=1000
                                                    resolution.enabled = true
                                                }
                                            }
                                        
/*---*/
function OptanonWrapper(){window.dataLayer.push({event:"OneTrustGroupsUpdated"})};