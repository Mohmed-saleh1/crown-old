function getCity(country_id) {
    let $ = django.jQuery;
    $.get('/trip/list/city/' + country_id, function (resp) {
        let cities_list = '<option value="" selected="">---------</option>'
        $.each(resp.data, function (i, item) {
            cities_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });
        $('#id_city').html(cities_list);
    });

    if ($('#id_place')) {
        let places_list = '<option value="" selected="">---------</option>'
        $('#id_place').html(places_list);
    }

    if ($('#id_area')) {
        let areas_list = '<option value="" selected="">---------</option>'
        $('#id_area').html(areas_list);
    }
}

function getPlace(city_id) {
    let $ = django.jQuery;
    $.get('/trip/list/place/' + city_id, function (resp) {
        let places_list = '<option value="" selected="">---------</option>'
        $.each(resp.data, function (i, item) {
            places_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });
        $('#id_place').html(places_list);
    });
}

function getArea(city_id) {
    let $ = django.jQuery;
    $.get('/trip/list/area/' + city_id, function (resp) {
        let area_list = '<option value="" selected="">---------</option>'
        $.each(resp.data, function (i, item) {
            area_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });
        $('#id_area').html(area_list);
    });
}