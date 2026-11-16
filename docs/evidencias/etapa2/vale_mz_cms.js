'use strict';
////////// Companies / API

/**
 * @typedef {{
    *       currentYear: string,
    *       itemsContainerQuery: string,
    *       yearsFieldQuery: string,
    *       categories: Array.<{title: string, internal_name: string, icon: string}>, 
    *       groupByYear: boolean,
    *       groupByQuarter: boolean,
    *       filterByCategory: boolean,
    *       categoryFieldQuery: string,
    *       getAllYears: boolean, 
    *       getByCompanies: boolean,
    *       paginate: boolean,
    *       paginationElementQuery: string,
    *       searchField: Element,
    *       items_per_page: number,
    *       maxPaginationItems: number,
    *       nextBeforeButtons: boolean,
    *       nextButtonText: string,
    *       prevButtonText: string,
    *       companiesFieldId: string,
    *       clearCallback: function,
    *       fillCallback: function(array, configDefinition),
    *       loadingCallback: function,
    *       loadedCallback: function,
    *       language: string,
    *       baseUrl: string,
    *       enableDebug: boolean
    * }}
    */

/**
 * @typedef {{
 *      bucket_version: number,
 *      category_internal_name: string,
 *      company_id: string,
 *      created_at: string,
 *      cvm_classification_id: string,
 *      cvm_published_at: string,
 *      document_id: string,
 *      download_link_id: string,
 *      elastic_id: string,
 *      elastic_pending_delete: boolean,
 *      elastic_pending_insert: boolean,
 *      extension_file: "pdf",
 *      external_id: string,
 *      file_date: string,
 *      file_name_original: string,
 *      file_origin: string,
 *      file_published_date: string,
 *      file_quarter: number,
 *      file_size: number,
 *      file_title: string,
 *      file_url: string,
 *      file_year: number,
 *      has_default_language: boolean,
 *      hits: string,
 *      id: string,
 *      import_batch_id: string,
 *      internal_name: string,
 *      is_automatic_send: boolean,
 *      is_deleted: boolean,
 *      is_published: boolean,
 *      is_visible: boolean,
 *      language_code: string,
 *      link_url: string,
 *      permalink: string,
 *      source: string
 * }} MZiQFile
 */
var configDefinition;

var enableDebug = true;

// Base URL
var BASE_API_URL = fmBase;
// Base API URL for CMS API
var BASE_API_CMS_URL = BASE_API_URL + '/api';

//TODO: Vai virar um array com IDs e Nome de compania
var COMPANIES = [
    {
        id: fmId,
        name: fmName
    }
];

/**
 * Returns selected company
 * 
 * @returns {string} The company ID;
 */
var getSelectedCompany = function () {
    return COMPANIES[0].id;
};

//////////////////#########################################//////////////////

////////// Page Events

/// Shows Loading - Might be site global
var startLoading = function () {
    loading.classList.remove("finished");
}

/// Hides Loading - Might be site global
var stopLoading = function () {
    loading.classList.add("finished");
}

//////////////////#########################################//////////////////

////////// Utils

// Get Files grouped by Category
var CMS_GET_FILES = BASE_API_CMS_URL + '/c/' + getSelectedCompany() + '/c/{0}/year/{1}/lang/{2}';

var getFilesGroupedByCategoryUrl = function (
    companyId,
    categoryId,
    year,
    lang,
    groupByQuarter,
    groupByYear
) {
    var targetUrl =
        BASE_API_CMS_URL +
        "/c/" +
        companyId +
        "/c/" +
        categoryId +
        "/year/" +
        year +
        "/lang/" +
        lang;

    if (groupByQuarter === true) targetUrl += "?byQuarter=true";
    if (groupByYear === true) targetUrl += "?byYear=true";

    return targetUrl;
};

/// Clear the tables
const clearTables = function () {
    var index = 1;
    var tableId = '#tabela_';
    while ($(tableId + index).length >= 1) {
        $(tableId + index + ' tr').remove();
        $('#table' + index).hide();
        index++;
    }
}

const orderPublishedDate = function (array) {
    return array.sort(function (a, b) {
        return new Date(b.file_published_date) - new Date(a.file_published_date)
    });
}

/**
 * Order files from publish date and group them by quarter.
 * 
 * @param {Array<>} array Files
 */
const orderByQuarter = function (array) {
    var ordened = array.sort(function (a, b) {
        return new Date(b.file_published_date) - new Date(a.file_published_date)
    });

    var grouped = [[],[],[],[]];
    array.forEach(function(item){
        grouped[(item.file_quarter || item.quarter)-1].push(item);
    });

    return grouped;
}

/**
 * Returns an array of category slugs.
 * 
 * @param {array} infoCategories The raw categories object
 * 
 * @returns {Array<string>} Array of category slugs.
 */
var loadCategories = function (infoCategories) {
    var internalNames = [];
    infoCategories.forEach(function (info) {
        internalNames.push(info.internal_name);
    });

    return internalNames;
}

/// Return the Url to Retrieve years given a set of subcategories
var getCategoryYearsURL = function (companyId) {
    return (
        BASE_API_URL + '/company/' + companyId + '/categoryInternalName/document/language/years'
    );
};

var getFilesByCategoriesUrl = function (companyId) {
    var targetUrl =
        BASE_API_URL + '/company/' + companyId + '/filter/categories/year/meta';

    return targetUrl;
};

var getFilesByCategoriesAllYearsUrl = function (companyId) {
    var targetUrl =
        BASE_API_URL + '/company/' + companyId + '/filter/categories/meta';

    return targetUrl;
};

/**
 * 
 * @param {keyof HTMLElementTagNameMap} type Type of the element.
 */
var newElement = function (type) {
    return document.createElement(type);
}

/**
 * This function makes `console.log` easier, simple than that.
 * @param {*} thisThing Anything you wanna log.
 */
function log(thisThing) {
    //if(enableDebug)
    console.log(thisThing);
}

/**
 * Get the category file icon URL.
 * 
 * @param {string} slug
 * @returns {string} The URL.
 */
var getCategoryIcon = function (slug, categories) {
    var image_url = '';

    categories.forEach(function (category, i) {
        if (category.internal_name === slug) {
            image_url = category.icon;
        }
    });

    return image_url;
}

////////// Load Html Files

/**
 * Fill the container with the following `files`.
 * 
 * @param {array} files The items to show up.
 * @param {configDefinition} settings The current configurtations.
 */
var FillPaginatedTable = function (files, settings, page) {
    document.querySelector(settings.itemsContainerQuery + ' > tbody').innerHTML = '';

    if (files.message || files.length === 0) {
        document.querySelector(settings.itemsContainerQuery).classList += " noItems";
        var noItemsRow = newElement('tr');
        noItemsRow.innerHTML = '<td colspan="3" style="text-align: center; opacity: .75">' + noFiles + '</td>';
        document.querySelector(settings.itemsContainerQuery + ' > tbody').appendChild(noItemsRow);

        return;
    } else {
        $(settings.itemsContainerQuery).removeClass('noItems');
    }

    files = orderPublishedDate(files);
    var currentAmount = 0;
    var offset = settings.items_per_page * (page - 1);
    for (var j = 0; (j < settings.items_per_page && j + offset < files.length); j++) {
        var i = offset + j;

        var file = files[i];

        var date = new Date(file.file_published_date);
        var dateFormated = date.toLocaleString(lang, {day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC'});

        var image_url = getCategoryIcon(file.internal_name, settings.categories);

        var eventRow = newElement('tr');
        eventRow.innerHTML = '<td class="icone"><a href="' + (file.link_url || file.permalink) + '" target="_blank"><img src="' + image_url + '" alt="' + file.file_title + '"/></a>' +
            '<td class="title"><span>' + file.file_title + '</span><br><span class="date">' + dateFormated + '</span>' +
            '<td class="copy"><button tabindex="-1" class="linkCopy" title="Copiar link." link="' + (file.link_url || file.permalink) + '"><span>' + copied + '</span></button>' +
            '<td class="download"><a href="' + (file.link_url || file.permalink) + '" target="_blank"></a>';

        document.querySelector(settings.itemsContainerQuery + ' > tbody').appendChild(eventRow);
        currentAmount++;
    }

    document.querySelectorAll(".linkCopy").forEach(function(item){
        data = item.getAttribute("link");

        item.addEventListener("click", function(e){
            item.classList.remove("done");

            const el = document.createElement('textarea');
            el.value = data;
            document.body.appendChild(el);
            el.select();

            document.execCommand('copy');
            document.body.removeChild(el);

            item.classList.add("done");
            console.log(data);
        });

    });

    pagination.querySelector(".results .amount").innerHTML = (offset+1) +' - '+ (offset + currentAmount);
    pagination.querySelector(".results .total").innerHTML = files.length;
}

/**
 * Fill the container with the following `files`.
 * 
 * @param {Array<MZiQFile>} files The items to show up.
 * @param {configDefinition} settings The current configurtations.
 * @param {number} page The current pagination page
 */
 var fillAllFiles = function (files, settings, page) {
    const filesTable = document.querySelector(settings.itemsContainerQuery);
    const itemsPerPage = settings.seeAll ? files.length : settings.items_per_page;
    console.log(itemsPerPage, "See all: "+ settings.seeAll);
    filesTable.style.height = filesTable.getBoundingClientRect().height;

    filesTable.tBodies[0].innerHTML = '';

    if (files.message || files.length === 0) {
        filesTable.classList += " noItems";

        var noItemsRow = filesTable.insertRow().insertCell();
        noItemsRow.setAttribute("colspan", "3");
        noItemsRow.style.textAlign = "center";
        noItemsRow.style.opacity = ".75";
        noItemsRow.innerHTML = noFiles;

        return;
    } else {
        filesTable.classList.remove('noItems');
    }

    files = orderPublishedDate(files);

    var currentAmount = 0;
    var offset = itemsPerPage * (page - 1);
    for (var j = 0; (j < itemsPerPage && j + offset < files.length); j++) {
        var i = offset + j;

        var file = files[i];

        var date = new Date(file.file_published_date);
        var dateFormated = date.toLocaleString(lang, {day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC'});
        var image_url = ((file.internal_name ? getCategoryIcon(file.internal_name, settings.categories) : false) || settings.categories[0].icon);
        var fileName = (file.file_title || file.filename);
        var fileLink = (file.link_url || file.permalink);

        var eventRow = filesTable.insertRow();
        eventRow.innerHTML = '<td class="icone"><img src="' + image_url + '" alt="' + fileName + '"/>' +
            '<td class="title"><span>' + fileName + '</span><br><span class="date">' + dateFormated + '</span>' +
            '<td class="copy"><button tabindex="-1" class="linkCopy" title="Copiar link." link="' + fileLink + '"><span>' + copied + '</span></button>' +
            '<td class="download"><a href="' + fileLink + '" target="_blank"></a>';

        currentAmount++; 
    }

    document.querySelectorAll(".linkCopy").forEach(function(item){
        var data = item.getAttribute("link");

        item.addEventListener("click", function(e){
            item.classList.remove("done");

            const el = document.createElement('textarea');
            el.value = data;
            document.body.appendChild(el);
            el.select();

            document.execCommand('copy');
            document.body.removeChild(el);

            item.classList.add("done");
            console.log(data);
        });

    });

    pagination.querySelector(".results .amount").innerHTML = (offset+1) +' - '+ (offset + currentAmount);
    pagination.querySelector(".results .total").innerHTML = files.length;
}

/**
 * Fill the container with the following `files`.
 * 
 * @param {array} files The items to show up.
 * @param {configDefinition} settings The current configurtations.
 */
 var FillByQuarter = function (files, settings, page) {
    const itemsContainer = document.querySelector(settings.itemsContainerQuery);
    itemsContainer.innerHTML = '';

    if (files.message || files.length === 0) {
        itemsContainer.classList.add("noItems");
        var noItemsRow = newElement('table');
        noItemsRow.innerHTML = '<tbody><td colspan="3" style="text-align: center; opacity: .75">' + noFiles + '</td></tbody>';
        document.querySelector(settings.itemsContainerQuery).appendChild(noItemsRow);

        return;
    } else {
        itemsContainer.classList.remove("noItems");
    }

    files = orderByQuarter(files);
    var amount = 0;
    files.forEach(function(quarter, i){
        if(quarter.length > 0){

            var suffix = 'º';
            console.log(language)
            if (language !== 'pt-BR') {
                if (i+1 == 1) {
                    suffix = 'st';
                }
                else if (i+1 == 2) {
                    suffix = 'nd';
                }
                else if (i+1 == 3) {
                    suffix = 'rd';
                }
                else if (i+1 == 4) {
                    suffix = 'th';
                }
            }

            var quarterName = (i+1) + suffix + " "+ trimestre + de + (quarter[0].file_year || quarter[0].year);
            var accordion = newElement("div");
            accordion.classList.add("accordion__item");

            accordion.innerHTML =   '<input type="checkbox" id="category'+ i +'" class="hiddenToggle toggle">'+
                                    '<label for="category'+ i +'" class="accordion__item__header"><i class="iconToggle"></i>'+ quarterName +'</label>'+
                                    '<div class="accordion__item__content files table-responsive">'+
                                        '<table class="table-arquivos ofContents" id="tabela_'+ i +'"><tbody></tbody></table>'+
                                    '</div>';

            document.querySelector(settings.itemsContainerQuery).appendChild(accordion);
            quarter.forEach(function(file){        
                var date = new Date(file.file_published_date);
                var dateFormated = date.toLocaleString(lang, {day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC'});
        
                var image_url = ((file.internal_name ? getCategoryIcon(file.internal_name, settings.categories) : false) || settings.categories[0].icon);
                var fileName = (file.file_title || file.filename);
                var fileLink = (file.link_url || file.permalink);
        
                var eventRow = newElement('tr');
                eventRow.innerHTML = '<td class="icone"><a href="' + fileLink + '" target="_blank"><img src="' + image_url + '" alt="' + file.file_title + '"/></a>' +
                    '<td class="title"><span>' + fileName + '</span><br><span class="date">' + dateFormated + '</span>' +
                    '<td class="copy"><button tabindex="-1" class="linkCopy" title="Copiar link." link="' + fileLink + '"><span>' + copied + '</span></button>' +
                    '<td class="download"><a href="' + fileLink + '" target="_blank"></a>';
        
                document.querySelector('#tabela_'+ i +' > tbody').appendChild(eventRow);
                amount++;
            });
        }
    });

    document.querySelectorAll(".linkCopy").forEach(function(item){
        var data = item.getAttribute("link");

        item.addEventListener("click", function(e){
            item.classList.remove("done");

            const el = document.createElement('textarea');
            el.value = data;
            document.body.appendChild(el);
            el.select();

            document.execCommand('copy');
            document.body.removeChild(el);

            item.classList.add("done");
            console.log(data);
        });

    });

    pagination.querySelector(".results .amount").innerHTML = amount;
}

/**
 * Retrieve documents from the MZiQ
 * 
 * @param {configDefinition} config Initialization settings.
 */
var mzcms = function (config) {
    /**
     * Initialization settings.
     * @type this
    */
    var _this = this;

    /**
     * Initialization settings.
     * @type config
    */
    this.config = config;
    // console.log(this.config);

    //Fill the companies dropdown and fill table on the change
    this.fillCompanies = function () {
        $(this.config.companiesFieldId).change(function () {
            var selectedCompany = $(this).val();

            if (_this.config.enableDebug) {
               // log('Selected Company ' + $(_this.config.companiesFieldId + ' option:selected').text() + ' - ' + selectedCompany);
               // log('Selected Category Id: ' + _this.config.category);
            }
            _this.config.clearCallback(false);
            _this.fillYears(selectedCompany);
        });

        for (var i = 0; i < COMPANIES.length; i++) {
            $(_this.config.companiesFieldId).append(
                $('<option>', {
                    value: COMPANIES[i].id,
                    text: COMPANIES[i].name
                })
            );
            if (i === 0)
                $(_this.config.companiesFieldId)
                    .val(COMPANIES[i].id)
                    .trigger('change');
        }
    };

    /// Fills the Years dropdown and maps the change in selected year
    this.fillYears = function (companyId) {
        var getYearsUrl = getCategoryYearsURL(companyId);
        $.ajax({
            type: 'POST',
            url: getYearsUrl,
            data: JSON.stringify({
                categoryInternalNames: loadCategories(_this.config.categories),
                language_code: _this.config.language
            }), // data
            success: function (response) {
                if (response.success) {
                    _this.formatYearsField(response.data);
                } else {
                    //TO-DO: Implement Error Handler
                }
            }, //success
            error: function (err) {
                //TO-DO: Implement Error Handler
            }, //error
            contentType: 'application/json',
            dataType: 'json'
        }); //ajax
    };

    this.updateFiles = function(){
        _this.config.loadingCallback();
        
        const searchTerm = _this.config.searchField.value;

        var filteredFiles = [];
        filteredFiles = _this.items;

        if(_this.config.getAllYears && searchTerm){
            var searchURL = "https://apicatalog.mziq.com/filemanager/elastic/company/" + getSelectedCompany() + "/search-documents?";

            const ajax = new XMLHttpRequest();
            const body = {
                term: searchTerm,
                language: language.replace("-", "_"),
                size: 100,
            };

            var first = "";
            for(var item in body){
                item = first + encodeURIComponent(item) +"="+ body[item];
                searchURL += item;
                first = "&";
            }

            ajax.addEventListener("load", function(e){
                var filenames = [];
                //console.log("start", filteredFiles.length);

                // Applying the search in all the normal files.
                filteredFiles = filteredFiles.filter(function(file){
                    var lowercaseTerm = searchTerm.toLowerCase();
                    var fileName = (file.file_title || file.filename).toLowerCase();
                    
                    var fileDate = new Date(file.file_published_date);
                    var formated = fileDate.toLocaleString(lang, {day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC'});
        
                    return (
                        (" "+ fileName +" ").indexOf(lowercaseTerm) !== -1 ||
                        (fileName +" ").indexOf(lowercaseTerm) !== -1 ||
                        (" "+ fileName).indexOf(lowercaseTerm) !== -1 ||
                        formated.indexOf(lowercaseTerm) !== -1
                    );
                });
                //console.log("first search", filteredFiles.length);

                // Storing file names, to easy the search.
                filteredFiles.forEach(function(item){
                    filenames.push(item.file_title);
                });

                // Removing duplicates from elastic search, and adding them to the main Array.
                var elasticUniqueFiles = [];
                JSON.parse(e.target.response).data.forEach(function(item){
                    if(filenames.indexOf(item.filename) === -1){
                        elasticUniqueFiles.push(item);
                    }
                });
                filteredFiles = elasticUniqueFiles.concat(filteredFiles);
                //console.log("pushed elastic search files", filteredFiles.length);

                // Filtering files from year
                if(_this.config.currentYear !== 'all'){
                    filteredFiles = filteredFiles.filter(function(file){
                        //console.log((file.filename || file.file_title), file);
                        return _this.config.currentYear == (file.year || file.file_year);
                    });
                }
                //console.log("filtered by year", filteredFiles.length);

                _this.updatePagination(filteredFiles.length);
                _this.config.fillCallback(filteredFiles, _this.config, _this.page);

                _this.config.loadedCallback();
            });
            ajax.open("GET", searchURL);
            ajax.send();
        }else {
            filteredFiles = filteredFiles.filter(function(file){
                var fileDate = new Date(file.file_published_date);
                var formated = fileDate.toLocaleString(lang, {day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'UTC'});
    
                return (
                    (file.file_title || file.filename).toLowerCase().indexOf(searchTerm.toLowerCase()) !== -1 ||
                    formated.indexOf(searchTerm.toLowerCase()) !== -1
                );
            });

            _this.updatePagination(filteredFiles.length);
            _this.config.fillCallback(filteredFiles, _this.config, _this.page);

            _this.config.loadedCallback();
        }
    };

    //Get files on API by config options 
    this.getFiles = function () {
        _this.config.loadingCallback();
        _this.year = _this.getSelectedYear();

        var url = '';
        var data = null;

        if (_this.config.groupByYear) {
           // log('NAO IMPLEMENTADO PARA LINX!!');
        } else if (_this.config.groupByQuarter) {
            url = getFilesGroupedByCategoryUrl(getSelectedCompany(), loadCategories(_this.config.categories), _this.getSelectedYear(), _this.config.language, true, false);
        } else if (_this.config.getAllYears) {
            url = getFilesByCategoriesAllYearsUrl(getSelectedCompany());

            if (_this.config.filterByCategory)
                var data = {
                    categoryInternalNames: loadCategories(_this.config.category),
                    language: _this.config.language,
                    published: true
                };
            else
                var data = {
                    categoryInternalNames: loadCategories(_this.config.categories),
                    language: _this.config.language,
                    published: true
                };

        } else if (_this.config.filterByCategory) {
            url = getFilesByCategoriesUrl(getSelectedCompany());

            var data = {
                year: _this.year,
                categories: loadCategories(_this.config.category),
                language: _this.config.language,
                published: true
            };
        } else {
            url = getFilesByCategoriesUrl(getSelectedCompany());
        }

        if (data == null) {
            var data = {
                year: _this.year,
                categories: loadCategories(_this.config.categories),
                language: _this.config.language,
                published: true
            };
        }

        $.ajax({
            type: 'POST',
            url: url,
            contentType: 'application/json',
            dataType: 'json',
            data: JSON.stringify(data),
            success: function (res) {
                if (res.success) {
                    _this.page = 1;
                    _this.items = res.data.document_metas;

                    if(_this.config.getAllYears && _this.config.yearsFieldQuery){
                        if(_this.config.currentYear !== "all") {
                            _this.items = _this.items.filter(
                                function(file) {
                                    return file.file_year == _this.config.currentYear;
                                }
                            );
                        }

                        if(_this.config.searchField.value) {
                            _this.page = 1;
                            _this.updateFiles();
                            
                            if(_this.searchListening !== true){
                                _this.page = 1;
                                _this.config.searchField.addEventListener("change", _this.updateFiles);
                                _this.searchListening = true;
                            }

                            _this.config.loadedCallback();
                            return;
                        }else {
                            _this.updatePagination(_this.items.length);
                            _this.config.fillCallback(_this.items, _this.config, _this.page);

                            if(_this.searchListening !== true){
                                _this.page = 1;
                                _this.config.searchField.addEventListener("change", _this.updateFiles);
                                _this.searchListening = true;
                            }

                            _this.config.loadedCallback();
                            return;
                        }
                    }

                    _this.updatePagination(_this.items.length);
                    _this.config.fillCallback(_this.items, _this.config, _this.page);
                    
                    if(_this.searchListening !== true){
                        _this.page = 1;
                        _this.config.searchField.addEventListener("change", _this.updateFiles);
                        _this.searchListening = true;
                    }
                } else {
                    //TO-DO: Handle Error
                }
                _this.config.loadedCallback();
            },

        });
    };

    /// Formats the Years Field and trigger the change to the first year to load the documentation
    this.formatYearsField = function (years) {
        if (years.length <= 0) {
            $(_this.config.yearsFieldQuery).hide();
            //_this.config.emptyFilesCallback();
        } else {
            $(_this.config.yearsFieldQuery).show();
        }

        for (var i = 0; i < years.length; i++) {
            var newOption = document.createElement("option");
            newOption.value = years[i];
            newOption.text = years[i];

            fano?.add(newOption);

            if (i === 0) {
                var changeEvent = new Event("change");

                if(_this.config.getAllYears){
                    if(fano.querySelectorAll("option[selected]").length === 0){
                        fano.dispatchEvent(changeEvent);
                    }
                }else {
                    newOption.selected = true;
                    
                    fano.dispatchEvent(changeEvent);
                }
            }
        }
    };

    this.formatCategoriesField = function () {
        if (typeof _this.config.categoryFieldQuery === undefined) {
            if (_this.config.enableDebug)// log('Category field not defined');
            return false;
        }

        document.querySelector(_this.config.categoryFieldQuery).innerHTML = '';
        _this.config.categories.forEach(function (category, i) {
            document.querySelector(_this.config.categoryFieldQuery).innerHTML +=
                '<option value="' + category.internal_name + '">' + category.title + '</options>';
        });
    }

    /**
     * Creates the structure of the pagination.
     */
    this.initPagination = function () {
        if (_this.config.paginate) {
            var pageInput = newElement('input');
            pageInput.setAttribute('type', 'hidden');
            pageInput.setAttribute('id', 'page');
            pageInput.setAttribute('value', '1');

            _this.pagesContainer = newElement('div');
            _this.pagesContainer.id = 'pagesContainer';
            _this.pagesContainer.className = 'pages';
            //// log(_this.pagesContainer);

            var paginationContainer = document.querySelector(_this.config.paginationElementQuery);

            if (_this.config.nextBeforeButtons) {
                _this.prevButton = newElement('button');
                _this.prevButton.className = 'prev';
                _this.prevButton.addEventListener('click', _this.toPage);
                _this.prevButton.innerHTML = _this.config.prevButtonText;
                _this.prevButton.setAttribute('page', 'prev');
                //// log(_this.prevButton);

                _this.nextButton = newElement('button');
                _this.nextButton.className = 'next';
                _this.nextButton.addEventListener('click', _this.toPage);
                _this.nextButton.innerHTML = _this.config.nextButtonText;
                _this.nextButton.setAttribute('page', 'next');
                //// log(_this.nextButton);

                paginationContainer.appendChild(_this.pagesContainer);
                paginationContainer.insertBefore(_this.prevButton, _this.pagesContainer);
                paginationContainer.insertBefore(_this.nextButton, _this.pagesContainer.nextSibling);
            }
        }
    }

    /**
     * Atualiza a paginação dos items.
     * 
     * @param {number} itemsAmount Quantidade de itens a serem paginados.
     
     * @returns {string|void} se `append` estiver `false` retornará os items em uma string.
     */
    this.updatePagination = function (itemsAmount) {
        if (_this.config.paginate === false) return false;

        var container = _this.config.paginationElementQuery ? _this.config.paginationElementQuery : 'nav.pagination';
        var maxItems = parseInt(_this.config.maxPaginationItems);
        var itemsPerPage = _this.config.seeAll ? itemsAmount : _this.config.items_per_page;

        var pages = Math.ceil(parseInt(itemsAmount) / parseInt(itemsPerPage));
        var page = parseInt(_this.getPage());

        if (pages <= 1) {
            $(container).fadeOut(100);
            return;
        } else {
            $(container).fadeIn(100);
        }


        _this.pagesContainer.innerHTML = '';

        var start = page - maxItems/2 + 1;
        if(start <= 2) {
            start = 1;
        }else if(start > pages - maxItems + 2) {
            start = pages - maxItems + 2;
        }

        var finish = start + maxItems - 2;
        if(finish > pages - 2){
            finish = pages;
        }

        // console.log("Max items: " + maxItems);
        // console.log('Start: ' + start);
        // console.log('Finish: ' + finish);

        if(start >= 3) {
            var more = newElement("span");
            more.innerHTML = '...';

            var button = newElement('button');
            button.setAttribute('page', 1);
            button.addEventListener('click', _this.toPage);
            button.innerHTML = '<span>1</span>';

            _this.pagesContainer.appendChild(button);
            _this.pagesContainer.appendChild(more);
        }

        for (var i = start; i <= finish; i++) {
            var button = newElement('button');
            button.addEventListener('click', _this.toPage);
            button.setAttribute('page', i);
            button.innerHTML = '<span>' + i + '</span>';

            if (page == i) {
                button.className += 'active';
            }

            _this.pagesContainer.appendChild(button);
        }

        if(finish <= pages - 2) {
            var more = newElement("span");
            more.innerHTML = '...';
            
            var button = newElement('button');
            button.setAttribute('page', pages);
            button.addEventListener('click', _this.toPage);
            button.innerHTML = '<span>' + pages + '</span>';

            this.pagesContainer.appendChild(more);
            this.pagesContainer.appendChild(button);
        }

        if (page <= 1) {
           // log(page + ' <= 1');
            _this.prevButton.className += ' disabled';
        } else {
           // log(page + ' > 1');
            $(_this.prevButton).removeClass('disabled');
        }

        if (page >= pages) {
           // log(page + ' + 1 >= ' + pages);
            _this.nextButton.className += ' disabled';
        } else {
           // log(page + ' + 1 < ' + pages);
            $(_this.nextButton).removeClass('disabled');
        }
    }

    /**
     * Change's the page
     * 
     * @this {HTMLButtonElement} The button who called this function.
     */
    this.toPage = function () {
        if (!this.getAttribute('page')) return;

        var pageNumber = this.getAttribute('page');
        //_this.log("To page: " + pageNumber);
        var curr = _this.getPage();

        if (pageNumber === 'prev') {
            _this.page = curr > 1 ? curr - 1 : 1;
        } else if (pageNumber === 'next') {
            _this.page = curr < Math.ceil(_this.items.length / _this.config.items_per_page) ? curr + 1 : Math.floor(_this.items.length / _this.config.items_per_page);
        } else {
            if (curr == pageNumber || typeof pageNumber === undefined) return;

            _this.page = pageNumber;
        }

        if(_this.config.searchField.value) {
            _this.updateFiles();
        }else {
            _this.updatePagination(_this.items.length);
            _this.config.fillCallback(_this.items, _this.config, _this.page);
        }
        
    }

    /**
     * Retorna a página atual a partir do campo tipo *`hidden`* `name="page"`.
     * 
     * @returns {number} - Número da página.
     */
    this.getPage = function () {
        return parseInt(_this.page);
    }

    /**
     * Returns selected year.
     * 
     * @returns {string} year.
    */
    this.getSelectedYear = function () {
        var theYear = document.querySelector(_this.config.yearsFieldQuery).value;

        _this.config.currentYear = theYear;
        if (_this.config.getAllYears) {
            return -1;
        } else {
            return theYear;
        }
    };

    //Event change on dropdown year
    document.querySelector(this.config.yearsFieldQuery).addEventListener("change", function () {
        var selectedYear = this.value;

        if (!selectedYear) {
            return;
        }
        _this.config.clearCallback(true);
        _this.searchListening = false;
        _this.getFiles();
    });

    //Event change on dropdown year
    allFiles?.addEventListener("change", function (e) {
        _this.config.seeAll = e.target.checked;
        _this.config.clearCallback(true);
        _this.searchListening = false;
        _this.getFiles();
    });

    this.categoryUpdate = function () {
        var selectedCategory = this.value;
        
        if (!selectedCategory) {
            if (_this.config.enableDebug)
                _this.log('Category undefined');

            return;
        }

        var image_url = getCategoryIcon(selectedCategory, _this.config.categories);

        _this.config.clearCallback(true);
        _this.config.category = [{ internal_name: selectedCategory, icon: image_url }];
        _this.getFiles();
    }

    this.log = function (thisThing) {
        //if(_this.config.enableDebug)
        console.log(thisThing);
    };

    /// Initializes the component
    this.init = function () {
        enableDebug = _this.config.enableDebug;
        if (_this.config.filterByCategory) {
            _this.formatCategoriesField();
            _this.config.category = [_this.config.categories[0]];
            $(_this.config.categoryFieldQuery).on('change', _this.categoryUpdate);
        }

        if (_this.config.getAllYears) {
            if(_this.config.yearsFieldQuery){
                _this.fillYears(getSelectedCompany());
            }
            _this.getFiles();
        } else if (!_this.config.getByCompanies) {
            _this.fillYears(getSelectedCompany());
        } else {
            _this.fillCompanies();
        }

        if (_this.config.paginate) {
            _this.initPagination();
        }

        _this.page = 1;
    };
};