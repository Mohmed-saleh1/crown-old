const subscribeUser = function(email) {
    var lang = $('#lang').val();
    var formData = new FormData();
    formData.append('email', email);
    $.ajaxSetup({
        headers: {
            "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]').value,
        }
    });
    $.ajax({
        url: '/' + lang + '/newsletter/subscribe/',
        type: 'post',
        dataType: 'json',
        cache: false,
        processData: false,
        contentType: false,
        data: formData,
        error: function (xhr) {
            console.error(xhr.statusText);
        },
        success: function (res) {
            if(res.status === 'failed'){
                $('.success').text('');
                $('.error').text(res.msg);
            } else{
                $('.success').text(res.msg);
                $('.error').text('');
                $('#newsletter-email').val(' ');
            }
        }
    });
};

$( document ).ready(function() {
    console.log( "ready!" );

    $('#submit-newsletter').on('click', () => {
        const email = $('#newsletter-email').val();
        subscribeUser(email);
    });
});