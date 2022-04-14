const subscribeUser = function (email) {
    $('#subscribe-loader').removeClass('hidden');
    $('#submit-newsletter').addClass('disabled');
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
            $('#subscribe-loader').addClass('hidden');
            $('#submit-newsletter').removeClass('disabled');
        },
        success: function (res) {
            if (res.status === 'failed') {
                $('.success').text('');
                $('.error').text(res.msg);
            } else {
                $('.success').text(res.msg);
                $('.error').text('');
                $('#newsletter-email').val(' ');
            }
            $('#subscribe-loader').addClass('hidden');
            $('#submit-newsletter').removeClass('disabled');
        }
    });
};

$(document).ready(function () {
    $('#submit-newsletter').on('click', () => {
        const email = $('#newsletter-email').val();
        subscribeUser(email);
    });
});

$(document).ready(function () {
    $('.carousel[data-type="multi"] .item').each(function () {
        var first = $(this)
        var next = $(this);
        for (var i = 0; i < 3; i++) {
            next = next.next();
            if (!next.length) {
                next = first;
            }
            next.children(':first-child').clone().appendTo($(this));
        }
    });
});