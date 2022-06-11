function print_reservation(reservation_id) {
  alert("test");

  $.get('/trip/list/city/' + country_id, function (resp) {
        let cities_list = '<option value="" selected="">---------</option>'
        $.each(resp.data, function (i, item) {
            cities_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });
        $('#id_city').html(cities_list);
    });
}