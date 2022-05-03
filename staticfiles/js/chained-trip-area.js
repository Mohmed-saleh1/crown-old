function replaceLast(find, replace, string) {
    var lastIndex = string.lastIndexOf(find);

    if (lastIndex === -1) {
        return string;
    }

    var beginString = string.substring(0, lastIndex);
    var endString = string.substring(lastIndex + find.length);

    return beginString + replace + endString;
}

function getCategories(id, hotel_id) {
    let $ = django.jQuery;
    $.get('/hotel/list/category/' + hotel_id, function (resp) {
        let category_list = ''
        $.each(resp.data, function (i, item) {
            category_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });


        $("#" + replaceLast('-hotel', '-categories', id)).html(category_list);
    });
}

function getTypes(id, hotel_id) {
    let $ = django.jQuery;
    $.get('/hotel/list/type/' + hotel_id, function (resp) {
        let category_list = ''
        $.each(resp.data, function (i, item) {
            category_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });


        $("#" + replaceLast('-hotel', '-types', id)).html(category_list);
    });
}

function getCategoriesAndTypes(id, hotel_id) {
    getCategories(id, hotel_id)
    getTypes(id, hotel_id)
}

function getCity(id, country_id) {
    let $ = django.jQuery;
    $.get('/trip/list/city/' + country_id, function (resp) {
        let cities_list = '<option value="" selected="">---------</option>'
        $.each(resp.data, function (i, item) {
            cities_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });
        $("#" + replaceLast('-country', '-city', id)).html(cities_list);
    });
}

function getHotel(id, city_id) {
    let $ = django.jQuery;
    $.get('/hotel/list/hotel/' + city_id, function (resp) {
        let hotels_list = '<option value="" selected="">---------</option>'
        $.each(resp.data, function (i, item) {
            hotels_list += '<option value="' + item.id + '">' + item.name + '</option>'
        });
        $("#" + replaceLast('-city', '-hotel', id)).html(hotels_list);
    });
}