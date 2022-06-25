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
    $('#submit-newsletter').click(function ($e) {
        $e.preventDefault();
        const email = $('#newsletter-email').val();
        subscribeUser(email);
    });
});

$(document).ready(function () {
    $('#why1 a').click(function ($e) {
        $e.preventDefault();
    });
});


///======Clone method
$(document).ready(function () {
    $("body").on("click", ".add_node_btn_frm_field", function (e) {
        var index = $(e.target).closest(".form_field_outer").find(".form_field_outer_row").length + 1;
        var cloned_el = $(e.target).closest(".form_field_outer_row").clone(true);

        $(e.target).closest(".form_field_outer").last().append(cloned_el).find(".remove_node_btn_frm_field:not(:first)").prop("disabled", false);

        $(e.target).closest(".form_field_outer").find(".remove_node_btn_frm_field").first().prop("disabled", true);

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='title[]']")
            .attr("id", "title_" + index)
            .attr("value", "0");

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='first_name[]']")
            .attr("id", "first_name_" + index)
            .attr("value", "");

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='middle_name[]']")
            .attr("id", "middle_name_" + index)
            .attr("value", "");

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='last_name[]']")
            .attr("id", "last_name_" + index)
            .attr("value", "");

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='inv_num[]']")
            .attr("id", "inv_num_" + index)
            .attr("value", "");

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='passport_num[]']")
            .attr("id", "passport_num_" + index)
            .attr("value", "");

        $(e.target)
            .closest(".form_field_outer")
            .find(".form_field_outer_row")
            .last()
            .find("*[name='phone[]']")
            .attr("id", "phone_" + index)
            .attr("value", "");


        console.log(cloned_el);
        //count++;
    });
});

$(document).ready(function () {
    $("body").on("click", ".add_new_frm_field_btn", function () {
        console.log("clicked");
        var index = $(".form_field_outer").find(".form_field_outer_row").length + 1;
        $(".form_field_outer").append(`
<div class="row form_field_outer_row">
  <div class="form-group col-md-6">
    <input type="text" class="form-control w_90" name="mobileb_no[]" id="mobileb_no_${index}" placeholder="Enter mobiel no." />
  </div>
  <div class="form-group col-md-4">
    <select name="no_type[]" id="no_type_${index}" class="form-control">
      <option>--Select type--</option>
      <option>Personal No.</option>
      <option>Company No.</option>
      <option>Parents No.</option>
    </select>
  </div>
  <div class="form-group col-md-2 add_del_btn_outer">
    <button class="btn_round add_node_btn_frm_field" title="Copy or clone this row">
      <i class="fas fa-copy"></i>
    </button>

    <button class="btn_round remove_node_btn_frm_field" disabled>
      <i class="fas fa-trash-alt"></i>
    </button>
  </div>
</div>
`);
        $(".form_field_outer").find(".remove_node_btn_frm_field:not(:first)").prop("disabled", false);
        $(".form_field_outer").find(".remove_node_btn_frm_field").first().prop("disabled", true);
    });
});

var flight_type = 1;
$(document).ready(function () {
    $('#search-flight').submit(function (e) {
        e.preventDefault()
        if (flight_type == 1) {
            location.href = "/en/reservation/search_result/" + $('#from_airport').val() + "/" + $('#to_airport').val() + "/" + $('#persons').val() + "/" + $('#infants').val() + "/" + $('#departure_date').val();
        } else {
            location.href = "/en/reservation/search_result/" + $('#from_airport').val() + "/" + $('#to_airport').val() + "/" + $('#persons').val() + "/" + $('#infants').val() + "/" + $('#departure_date').val() + "/" + $('#return_date').val();
        }

    })

    $("input[name=flight_type]").change(function () {
        if (this.value === "1") {
            $('#return_date_div').addClass('hidden')
            $("input").attr("required", "false");
            flight_type = 1
        } else {
            $('#return_date_div').removeClass('hidden')
            $("input").attr("required", "tru");
            flight_type = 2
        }

    });

    $("body").on("click", ".remove_node_btn_frm_field", function () {
        $(this).closest(".form_field_outer_row").remove();
        console.log("success");
    });

    $("body").on("click", "#reserve-flights-button", function (e) {
        e.preventDefault()

        var departure_flight = $("input[name='departure_flight']:checked").val();
        var return_flight = $("input[name='return_flight']:checked").val();
        var persons = $("input[name='persons']").val();
        var infants = $("input[name='infants']").val();

        if (!departure_flight) {
            departure_flight = 0;
        }

        if (!return_flight) {
            return_flight = 0;
        }

        if (!persons) {
            persons = 0;
        }

        if (!infants) {
            infants = 0;
        }

        location.href = "/en/admin/reservation/reservationgroup/add/?flight_departure=" + departure_flight + "&flight_return=" + return_flight + "&persons=" + persons+ "&infants=" + infants;
    });
});