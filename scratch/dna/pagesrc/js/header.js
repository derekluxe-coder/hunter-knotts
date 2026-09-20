function CloseRedirect(destination) {

    if (destination === 'back') {
        console.log('back');
        history.back();
    }

    if (destination === 'stay') {
        console.log('stay');
        let kitNum = $("#kit_num");
        $(".overlay").css("display","none");
        kitNum.val('').trigger( "keyup" );
        kitNum.focus();
    }

    if (destination === 'multi') {
        console.log('multi');
        $(".overlay").css("display","none");
    }

}

function AccessOverlay(message, redirect){
    if (redirect === undefined) {
        redirect = 'back';
    }
    $(document).ready(function() {
        if(message){
            $(".lg-max-message").text(message);
            $(".overlay").css("display","block");
        }
        if(redirect) {
            if(redirect == 'back'){
                $(".max-exit").attr("onclick","CloseRedirect('back'); return false;");
            }
            else if(redirect == 'stay'){
                $(".max-exit").attr("onclick","CloseRedirect('stay'); return false;");
            }
            else if(redirect == 'multi'){
                $(".max-exit").attr("onclick","CloseRedirect('multi'); return false;");
            }
            else if(redirect == 'close'){
                $(".max-exit").attr("onclick", "window.close();");
            }
            else {
                $(".max-exit").attr("onclick", "window.location.href = '"+redirect+"'; return false;");
            }

        }

    });

}
